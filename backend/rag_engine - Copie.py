import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer
import requests
import json
from typing import List, Dict
import uuid
from config_manager import ConfigManager
from metrics_tracker import MetricsTracker

class RAGEngine:
    def __init__(self):
        # Gestionnaires de config et métriques
        self.config = ConfigManager()
        self.metrics = MetricsTracker()
        
        # Initialiser ChromaDB
        self.chroma_client = chromadb.PersistentClient(path="./chroma_db")
        
        # Créer ou récupérer la collection
        try:
            self.collection = self.chroma_client.get_collection("knowledge_base")
        except:
            self.collection = self.chroma_client.create_collection("knowledge_base")
        
        # Modèle d'embeddings (français et anglais)
        embedding_model = self.config.get('embeddings', 'model')
        self.embedding_model = SentenceTransformer(embedding_model)
        
        # Configuration Ollama
        self.ollama_url = "http://localhost:11434/api/generate"
        self.model = self.config.get('llm', 'model')
        
    def get_config(self) -> Dict:
        """Retourne la configuration actuelle"""
        return self.config.get_all()
    
    def update_config(self, section: str, values: Dict) -> Dict:
        """Met à jour une section de config"""
        validation = self.config.validate_config()
        if validation['valid']:
            self.config.update_section(section, values)
            return {'success': True, 'message': 'Configuration mise à jour'}
        else:
            return {'success': False, 'errors': validation['errors']}
        
    def _generate_embeddings(self, texts: List[str]) -> List[List[float]]:
        """Générer les embeddings pour une liste de textes"""
        return self.embedding_model.encode(texts).tolist()
    
    def _chunk_text(self, text: str, chunk_size: int = None, overlap: int = None) -> List[str]:
        """Découper le texte en chunks avec overlap"""
        # Utiliser les valeurs de config si non spécifiées
        if chunk_size is None:
            chunk_size = self.config.get('chunking', 'chunk_size')
        if overlap is None:
            overlap = self.config.get('chunking', 'chunk_overlap')
        
        words = text.split()
        chunks = []
        
        for i in range(0, len(words), chunk_size - overlap):
            chunk = ' '.join(words[i:i + chunk_size])
            if chunk:
                chunks.append(chunk)
        
        return chunks
    
    def ingest_text(self, text: str, source: str = "manual"):
        """Ingérer du texte dans la base vectorielle"""
        # Découper en chunks
        chunks = self._chunk_text(text)
        
        # Générer les embeddings
        embeddings = self._generate_embeddings(chunks)
        
        # Générer des IDs uniques
        ids = [str(uuid.uuid4()) for _ in chunks]
        
        # Métadonnées
        metadatas = [{"source": source, "chunk_index": i} for i in range(len(chunks))]
        
        # Ajouter à ChromaDB
        self.collection.add(
            embeddings=embeddings,
            documents=chunks,
            metadatas=metadatas,
            ids=ids
        )
        
        return {"chunks": len(chunks)}
    
    def ingest_file(self, file_path: str, filename: str):
        """Ingérer un fichier (support pour PDF, DOCX, TXT, HTML)"""
        from document_processor import DocumentProcessor
        
        processor = DocumentProcessor()
        result = processor.process_file(file_path)
        
        # result est maintenant un Dict avec 'text', 'method', 'analysis'
        text = result['text']
        method = result.get('method', 'unknown')
        
        # Ajouter les infos de méthode à la source
        source_info = f"{filename} (méthode: {method})"
        
        ingestion_result = self.ingest_text(text, source=source_info)
        ingestion_result['extraction_method'] = method
        ingestion_result['extraction_analysis'] = result.get('analysis', {})
        
        return ingestion_result
    
    def query(self, question: str, n_results: int = None) -> Dict:
        """Interroger le système RAG avec tracking des métriques"""
        # Générer un ID unique pour cette requête
        query_id = str(uuid.uuid4())
        
        # Démarrer le tracking
        self.metrics.start_query(query_id, question)
        
        try:
            # Utiliser config si n_results non spécifié
            if n_results is None:
                n_results = self.config.get('search', 'n_results')
            
            # Générer l'embedding de la question
            question_embedding = self._generate_embeddings([question])[0]
            
            # Rechercher dans ChromaDB
            results = self.collection.query(
                query_embeddings=[question_embedding],
                n_results=n_results
            )
            
            # Extraire les documents pertinents et distances
            relevant_docs = results['documents'][0] if results['documents'] else []
            distances = results['distances'][0] if results.get('distances') else []
            sources = [m['source'] for m in results['metadatas'][0]] if results['metadatas'] else []
            
            # Calculer le score de confiance basé sur les distances
            confidence = self._calculate_confidence(distances)
            
            # Construire le contexte
            context = "\n\n".join(relevant_docs)
            
            # Générer la réponse avec Ollama
            answer, tokens_used = self._generate_answer_with_metrics(question, context)
            
            # Terminer le tracking et obtenir les KPIs
            kpis = self.metrics.end_query(
                query_id=query_id,
                answer=answer,
                sources=list(set(sources)),
                method='rag',
                tokens_used=tokens_used,
                confidence=confidence
            )
            
            return {
                "answer": answer,
                "sources": list(set(sources)),
                "confidence": confidence,
                "kpis": kpis
            }
            
        except Exception as e:
            # En cas d'erreur, tracker quand même
            error_answer = f"Erreur lors de la génération de la réponse: {str(e)}"
            self.metrics.end_query(
                query_id=query_id,
                answer=error_answer,
                sources=[],
                error=str(e),
                confidence=0.0
            )
            
            return {
                "answer": error_answer,
                "sources": [],
                "confidence": 0.0,
                "kpis": {}
            }
    
    def _calculate_confidence(self, distances: List[float]) -> float:
        """
        Calcule un score de confiance basé sur les distances des résultats
        Distance faible = haute similarité = haute confiance
        """
        if not distances:
            return 0.0
        
        # Convertir distance en similarité (distance euclidienne)
        # Plus la distance est proche de 0, meilleure est la similarité
        similarities = [1 / (1 + d) for d in distances]
        
        # Moyenne pondérée (premier résultat compte plus)
        weights = [1.0, 0.7, 0.5, 0.3, 0.2][:len(similarities)]
        weighted_sim = sum(s * w for s, w in zip(similarities, weights)) / sum(weights[:len(similarities)])
        
        # Normaliser entre 0 et 1
        confidence = min(weighted_sim, 1.0)
        
        return round(confidence, 2)
    
    def _generate_answer_with_metrics(self, question: str, context: str) -> tuple[str, int]:
        """Génère une réponse et compte les tokens utilisés"""
        prompt = f"""Tu es un assistant IA utile. Réponds à la question en te basant UNIQUEMENT sur le contexte fourni.
Si la réponse n'est pas dans le contexte, dis "Je ne trouve pas cette information dans ma base de connaissances."

Contexte:
{context}

Question: {question}

Réponse:"""
        
        try:
            temperature = self.config.get('llm', 'temperature')
            max_tokens = self.config.get('llm', 'max_tokens')
            timeout = self.config.get('llm', 'timeout')
            
            response = requests.post(
                self.ollama_url,
                json={
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "temperature": temperature,
                        "num_predict": max_tokens
                    }
                },
                timeout=timeout
            )
            
            if response.status_code == 200:
                result = response.json()
                answer = result.get('response', '')
                
                # Estimer les tokens (approximation)
                tokens_prompt = len(prompt.split())
                tokens_response = len(answer.split())
                total_tokens = tokens_prompt + tokens_response
                
                return answer, total_tokens
            else:
                return "Erreur lors de la génération de la réponse.", 0
                
        except requests.exceptions.ConnectionError:
            return "Impossible de se connecter à Ollama. Assurez-vous qu'Ollama est démarré avec 'ollama serve'.", 0
        except Exception as e:
            return f"Erreur: {str(e)}", 0
    
    def get_stats(self) -> Dict:
        """Obtenir les statistiques de la base"""
        count = self.collection.count()
        return {
            "total_documents": count,
            "model": self.model,
            "embedding_model": "paraphrase-multilingual-MiniLM-L12-v2"
        }
    
    def reset(self):
        """Réinitialiser la base de données"""
        self.chroma_client.delete_collection("knowledge_base")
        self.collection = self.chroma_client.create_collection("knowledge_base")
