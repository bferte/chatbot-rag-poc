from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import uvicorn
from rag_engine import RAGEngine
import os
import time
from datetime import datetime


# Import admin routes
from admin_routes import router as admin_router, log_query, calculate_reliability

app = FastAPI(title="RAG Chatbot API")

# Configuration CORS pour permettre les requêtes depuis le frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialiser le moteur RAG
rag_engine = RAGEngine()

# Inclure les routes admin
app.include_router(admin_router)

class Query(BaseModel):
    question: str
    
class ChatResponse(BaseModel):
    answer: str
    sources: List[str]
    confidence: Optional[float] = 0.0
    kpis: Optional[dict] = {}

@app.get("/")
async def root():
    return {"message": "RAG Chatbot API is running"}

@app.post("/chat", response_model=ChatResponse)
async def chat(query: Query):
    """Endpoint pour poser une question au chatbot"""
    try:
        # Mesurer le temps de réponse
        start_time = time.time()
        
        # Générer la réponse
        result = rag_engine.query(query.question)
        
        # Calculer le temps
        response_time = time.time() - start_time
        
        # Calculer la fiabilité
        reliability = calculate_reliability(
            query.question,
            result["answer"],
            result["sources"],
            result.get("context", "")
        )
        
        # Préparer les KPIs
        kpis = {
            "response_time": round(response_time, 2),
            "reliability": reliability,
            "sources_count": len(result["sources"]),
            "tokens_used": result.get("tokens_used", 0)
        }
        
        # Logger pour analytics
        log_query({
            "question": query.question,
            "answer": result["answer"],
            "response_time": response_time,
            "tokens_used": result.get("tokens_used"),
            "reliability": reliability,
            "sources": result["sources"],
            "context": result.get("context")
        })
        
        return ChatResponse(
            answer=result["answer"],
            sources=result["sources"],
            confidence=result.get("confidence", 0.0),
            kpis=kpis
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# === ENDPOINTS BACK-OFFICE ===

@app.get("/config")
async def get_config():
    """Obtenir la configuration actuelle"""
    try:
        config = rag_engine.get_config()
        return config
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.put("/config/{section}")
async def update_config(section: str, values: dict):
    """Mettre à jour une section de configuration"""
    try:
        result = rag_engine.update_config(section, values)
        if result['success']:
            return result
        else:
            raise HTTPException(status_code=400, detail=result.get('errors', {}))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/config/reset")
async def reset_config():
    """Réinitialiser la configuration aux valeurs par défaut"""
    try:
        rag_engine.config.reset_to_default()
        return {"message": "Configuration réinitialisée"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/metrics/summary")
async def get_metrics_summary(last_n: int = 100):
    """Obtenir le résumé des KPIs"""
    try:
        summary = rag_engine.metrics.get_kpis_summary(last_n)
        return summary
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/metrics/recent")
async def get_recent_queries(limit: int = 10):
    """Obtenir les requêtes récentes avec leurs KPIs"""
    try:
        queries = rag_engine.metrics.get_recent_queries(limit)
        return {"queries": queries}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/metrics/trends")
async def get_performance_trends(periods: int = 10):
    """Obtenir les tendances de performance"""
    try:
        trends = rag_engine.metrics.get_performance_trends(periods)
        return trends
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/metrics/clear")
async def clear_metrics():
    """Effacer toutes les métriques"""
    try:
        rag_engine.metrics.clear_metrics()
        return {"message": "Métriques effacées"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/ingest/text")
async def ingest_text(content: str, source: str = "manual"):
    """Ingérer du texte directement"""
    try:
        rag_engine.ingest_text(content, source)
        return {"message": "Text ingested successfully", "source": source}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/ingest/file")
async def ingest_file(file: UploadFile = File(...)):
    """Ingérer un fichier (PDF, DOCX, TXT, HTML)"""
    # On définit un chemin relatif simple : un dossier 'temp' dans le projet
    # On s'assure que le dossier existe
    upload_dir = "temp"
    if not os.path.exists(upload_dir):
        os.makedirs(upload_dir)

    file_path = os.path.join(upload_dir, file.filename)
    
    try:
        print(f"📥 Réception du fichier: {file.filename}")
        
        # Écriture du fichier
        with open(file_path, "wb") as f:
            content = await file.read()
            f.write(content)
        
        print(f"   Sauvegarde réussie dans: {file_path}")
        
        # Ingérer le fichier via le moteur RAG
        result = rag_engine.ingest_file(file_path, file.filename)
        
        # Nettoyage
        if os.path.exists(file_path):
            os.remove(file_path)
            
        return {
            "message": "File ingested successfully",
            "filename": file.filename,
            "chunks": result.get("chunks", 0)
        }
    except Exception as e:
        print(f"❌ Erreur: {str(e)}")
        if os.path.exists(file_path):
            os.remove(file_path)
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/stats")
async def get_stats():
    """Obtenir les statistiques de la base de connaissances"""
    try:
        stats = rag_engine.get_stats()
        
        # Ajouter les stats d'extraction si disponibles
        from document_processor import DocumentProcessor
        processor = DocumentProcessor()
        extraction_stats = processor.get_stats()
        
        stats['extraction_stats'] = extraction_stats
        
        return stats
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/inspect")
async def inspect_database(limit: int = 50):
    """Récupère les documents et leurs métadonnées sémantiques"""
    try:
        data = rag_engine.collection.get(limit=limit, include=["metadatas", "documents"])
        
        items = []
        for i in range(len(data['ids'])):
            items.append({
                "id": data['ids'][i],
                "filename": data['metadatas'][i].get('filename', 'N/A'),
                "subject": data['metadatas'][i].get('subject', 'N/A'),
                "method": data['metadatas'][i].get('method', 'text'),
                "content": data['documents'][i][:5000] + "...",
                "date": data['metadatas'][i].get('ingested_at', '')
            })
        return {"total": rag_engine.collection.count(), "items": items}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/reset")
async def reset_database():
    """Réinitialiser la base de données vectorielle"""
    try:
        rag_engine.reset()
        return {"message": "Database reset successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
