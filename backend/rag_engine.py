import chromadb
import uuid
import requests
from datetime import datetime
from typing import List, Dict
from sentence_transformers import SentenceTransformer

# Imports des gestionnaires locaux
from config_manager import ConfigManager
from metrics_tracker import MetricsTracker
from document_processor import DocumentProcessor

class RAGEngine:
    def __init__(self):
        # 1. Initialisation des gestionnaires (CORRIGE LES ERREURS 500)
        self.config = ConfigManager()
        self.metrics = MetricsTracker()
        
        # 2. Initialiser ChromaDB
        self.chroma_client = chromadb.PersistentClient(path="./chroma_db")
        try:
            self.collection = self.chroma_client.get_collection("knowledge_base")
        except:
            self.collection = self.chroma_client.create_collection("knowledge_base")
        
        # 3. Charger le modèle d'embeddings
        model_name = self.config.get('embeddings', 'model')
        self.embedding_model = SentenceTransformer(model_name)
        
        # 4. Paramètres Ollama
        self.ollama_url = "http://localhost:11434/api/generate"

    # --- MÉTHODES POUR L'ADMIN (Répare /config et /stats) ---
    def get_config(self) -> Dict:
        return self.config.get_all()

    def update_config(self, section: str, values: Dict) -> Dict:
        self.config.update_section(section, values)
        return {"success": True}

    def get_stats(self) -> Dict:
        """Indispensable pour la barre latérale et l'admin"""
        return {
            "total_documents": self.collection.count(),
            "model": self.config.get('llm', 'model'),
            "embedding_model": self.config.get('embeddings', 'model')
        }

    def reset(self):
        """Réinitialisation de la base"""
        self.chroma_client.delete_collection("knowledge_base")
        self.collection = self.chroma_client.create_collection("knowledge_base")

    # --- LOGIQUE D'INGESTION AVEC LABELS ---
    def ingest_file(self, file_path: str, filename: str):
        processor = DocumentProcessor()
        result = processor.process_file(file_path)
        
        # Métadonnées sémantiques (La logique "Grenouille")
        extra_meta = {
            "filename": filename,
            "subject": result.get('labels', 'général'),
            "method": result.get('method', 'text'),
            "ingested_at": datetime.now().isoformat()
        }
        
        return self._add_to_collection(result['text'], extra_meta)

    def ingest_text(self, text: str, source: str = "manual"):
        extra_meta = {
            "filename": source,
            "subject": "saisie manuelle",
            "method": "manual",
            "ingested_at": datetime.now().isoformat()
        }
        return self._add_to_collection(text, extra_meta)

    def _add_to_collection(self, text, metadata):
        # Utilisation de la config pour le découpage
        chunk_size = self.config.get('chunking', 'chunk_size')
        overlap = self.config.get('chunking', 'chunk_overlap')
        
        # Chunking par mots
        words = text.split()
        chunks = []
        for i in range(0, len(words), chunk_size - overlap):
            chunk = ' '.join(words[i:i + chunk_size])
            if chunk: chunks.append(chunk)

        if not chunks: chunks = [text]

        embeddings = self.embedding_model.encode(chunks).tolist()
        ids = [str(uuid.uuid4()) for _ in chunks]
        
        metadatas = []
        for i, _ in enumerate(chunks):
            m = metadata.copy()
            m["chunk_id"] = i
            metadatas.append(m)

        self.collection.add(documents=chunks, embeddings=embeddings, metadatas=metadatas, ids=ids)
        return {"chunks": len(chunks)}

    # --- LOGIQUE DE CHAT ---
    def query(self, question: str):
        # 1. Recherche
        n_results = self.config.get('search', 'n_results')
        query_emb = self.embedding_model.encode([question])[0].tolist()
        
        results = self.collection.query(
            query_embeddings=[query_emb],
            n_results=n_results
        )
        
        # 2. Contexte avec labels
        context_parts = []
        sources = []
        for doc, meta in zip(results['documents'][0], results['metadatas'][0]):
            sources.append(meta['filename'])
            context_parts.append(f"[Fichier: {meta['filename']} | Sujet: {meta['subject']}]\nContenu: {doc}")
        
        context = "\n\n---\n\n".join(context_parts)
        
        # 3. Appel Ollama
        prompt = f"""Tu es un assistant expert. Réponds en utilisant UNIQUEMENT le contexte suivant. 
Si les documents parlent de sujets différents, précise-le.

CONTEXTE :
{context}

QUESTION : {question}

RÉPONSE :"""
        
        try:
            r = requests.post(
                self.ollama_url,
                json={
                    "model": self.config.get('llm', 'model'),
                    "prompt": prompt,
                    "stream": False,
                    "options": {"temperature": self.config.get('llm', 'temperature')}
                },
                timeout=self.config.get('llm', 'timeout')
            )
            answer = r.json().get('response', 'Erreur de réponse.')
            
            return {
                "answer": answer,
                "sources": list(set(sources)),
                "context": context,
                "tokens_used": len(prompt.split()) + len(answer.split())
            }
        except Exception as e:
            return {"answer": f"Erreur Ollama : {str(e)}", "sources": [], "context": ""}