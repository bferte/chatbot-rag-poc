"""
Admin endpoints pour le backoffice
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
import json
import os

router = APIRouter(prefix="/admin", tags=["admin"])

# Stockage en mémoire pour les analytics (à remplacer par une vraie DB en production)
queries_log = []
settings_storage = {}

# Models
class RAGSettings(BaseModel):
    chunk_size: int = 500
    chunk_overlap: int = 50
    n_results: int = 3
    similarity_threshold: float = 0.5
    rerank_results: bool = True
    embedding_model: str = "paraphrase-multilingual-MiniLM-L12-v2"
    llm_model: str = "llama3.2"
    llm_temperature: float = 0.3
    llm_max_tokens: int = 1000
    text_density_threshold: float = 0.3
    visual_complexity_threshold: float = 0.5
    force_method: str = "auto"
    cache_enabled: bool = False
    log_level: str = "INFO"
    max_file_size: int = 5

class QueryLog(BaseModel):
    id: str
    question: str
    answer: str
    response_time: float
    tokens_used: Optional[int] = None
    reliability: int  # Score 0-100
    sources: List[str]
    sources_count: int
    context: Optional[str] = None
    timestamp: str

# Endpoints Dashboard
@router.get("/dashboard")
async def get_dashboard():
    """Dashboard KPIs et activité récente"""
    
    # Calculer les KPIs
    total_queries = len(queries_log)
    avg_response_time = sum(q['response_time'] for q in queries_log) / total_queries if total_queries > 0 else 0
    avg_reliability = sum(q['reliability'] for q in queries_log) / total_queries if total_queries > 0 else 0
    
    # Activité récente (dernières 10)
    recent_activity = [
        {
            "type": "Query",
            "description": q['question'][:50] + "..." if len(q['question']) > 50 else q['question'],
            "timestamp": q['timestamp']
        }
        for q in sorted(queries_log, key=lambda x: x['timestamp'], reverse=True)[:10]
    ]
    
    # Requêtes par jour (7 derniers jours)
    today = datetime.now()
    queries_by_day = {
        "labels": [],
        "values": []
    }
    
    for i in range(6, -1, -1):
        date = today - timedelta(days=i)
        date_str = date.strftime("%Y-%m-%d")
        queries_by_day["labels"].append(date.strftime("%d/%m"))
        
        count = sum(1 for q in queries_log if q['timestamp'].startswith(date_str))
        queries_by_day["values"].append(count)
    
    # Temps de réponse (dernières 10 requêtes)
    recent_queries = sorted(queries_log, key=lambda x: x['timestamp'], reverse=True)[:10]
    response_times = {
        "labels": [f"Q{i+1}" for i in range(len(recent_queries))],
        "values": [q['response_time'] for q in recent_queries]
    }
    
    return {
        "total_documents": 0,  # À obtenir depuis RAG engine
        "total_queries": total_queries,
        "avg_response_time": avg_response_time,
        "avg_reliability": avg_reliability,
        "recent_activity": recent_activity,
        "queries_by_day": queries_by_day,
        "response_times": response_times
    }

@router.get("/documents")
async def get_documents():
    """Liste tous les documents indexés"""
    
    # TODO: Implémenter la récupération depuis ChromaDB
    # Pour l'instant retourner un exemple
    return [
        {
            "id": "doc1",
            "source": "example.pdf",
            "method": "ocr",
            "chunks": 5,
            "created_at": datetime.now().isoformat()
        }
    ]

@router.delete("/documents/{doc_id}")
async def delete_document(doc_id: str):
    """Supprimer un document spécifique"""
    
    # TODO: Implémenter la suppression depuis ChromaDB
    return {"message": "Document deleted"}

# Settings
@router.get("/settings")
async def get_settings():
    """Récupérer la configuration actuelle"""
    
    if not settings_storage:
        # Retourner les valeurs par défaut
        return RAGSettings().dict()
    
    return settings_storage

@router.post("/settings")
async def save_settings(settings: RAGSettings):
    """Sauvegarder la configuration"""
    
    global settings_storage
    settings_storage = settings.dict()
    
    # Sauvegarder dans un fichier
    with open("/tmp/rag_settings.json", "w") as f:
        json.dump(settings_storage, f, indent=2)
    
    return {"message": "Settings saved successfully", "settings": settings_storage}

# Analytics
@router.get("/analytics")
async def get_analytics(
    from_date: Optional[str] = None,
    to_date: Optional[str] = None
):
    """Récupérer les analytics avec filtrage par date"""
    
    filtered_queries = queries_log
    
    if from_date:
        filtered_queries = [q for q in filtered_queries if q['timestamp'] >= from_date]
    
    if to_date:
        filtered_queries = [q for q in filtered_queries if q['timestamp'] <= to_date]
    
    return {
        "queries": filtered_queries
    }

@router.get("/queries/{query_id}")
async def get_query_details(query_id: str):
    """Détails d'une requête spécifique"""
    
    query = next((q for q in queries_log if q['id'] == query_id), None)
    
    if not query:
        raise HTTPException(status_code=404, detail="Query not found")
    
    return query

# Knowledge Base Management
@router.get("/knowledge/stats")
async def get_knowledge_stats():
    """Statistiques de la base de connaissances"""
    
    # TODO: Obtenir les vraies stats de ChromaDB
    db_path = "/home/claude/chatbot-rag-poc/backend/chroma_db"
    
    size_bytes = 0
    if os.path.exists(db_path):
        for dirpath, dirnames, filenames in os.walk(db_path):
            for filename in filenames:
                filepath = os.path.join(dirpath, filename)
                size_bytes += os.path.getsize(filepath)
    
    return {
        "size_bytes": size_bytes,
        "vectors_count": 0,  # À obtenir de ChromaDB
        "dimensions": 384
    }

@router.post("/knowledge/optimize")
async def optimize_knowledge():
    """Optimiser la base de données vectorielle"""
    
    # TODO: Implémenter l'optimisation ChromaDB
    return {"message": "Database optimized"}

@router.post("/knowledge/rebuild")
async def rebuild_index():
    """Reconstruire l'index vectoriel"""
    
    # TODO: Implémenter la reconstruction
    return {"message": "Index rebuilt"}

@router.get("/knowledge/export")
async def export_knowledge():
    """Exporter la base de connaissances"""
    
    # TODO: Implémenter l'export
    from fastapi.responses import FileResponse
    
    export_data = {
        "exported_at": datetime.now().isoformat(),
        "documents": [],
        "settings": settings_storage
    }
    
    # Sauvegarder temporairement
    export_path = f"/tmp/knowledge_export_{int(datetime.now().timestamp())}.json"
    with open(export_path, "w") as f:
        json.dump(export_data, f, indent=2)
    
    return FileResponse(
        export_path,
        media_type="application/json",
        filename=f"knowledge-base-{datetime.now().strftime('%Y%m%d')}.json"
    )

# Fonction helper pour logger une requête
def log_query(query_data: Dict[str, Any]):
    """Enregistrer une requête dans les logs"""
    
    query_log = {
        "id": f"query_{int(datetime.now().timestamp() * 1000)}",
        "question": query_data.get("question", ""),
        "answer": query_data.get("answer", ""),
        "response_time": query_data.get("response_time", 0.0),
        "tokens_used": query_data.get("tokens_used"),
        "reliability": query_data.get("reliability", 0),
        "sources": query_data.get("sources", []),
        "sources_count": len(query_data.get("sources", [])),
        "context": query_data.get("context"),
        "timestamp": datetime.now().isoformat()
    }
    
    queries_log.append(query_log)
    
    # Limiter à 1000 dernières requêtes en mémoire
    if len(queries_log) > 1000:
        queries_log.pop(0)

# Fonction helper pour calculer la fiabilité
def calculate_reliability(query: str, answer: str, sources: List[str], context: str) -> int:
    """
    Calcule un score de fiabilité basé sur plusieurs critères
    
    Score de 0 à 100:
    - 40 points: Nombre de sources (max 3 sources)
    - 30 points: Longueur de la réponse (indicateur de détail)
    - 30 points: Présence de mots-clés de certitude vs incertitude
    """
    
    score = 0
    
    # Sources (40 points max)
    sources_score = min(len(sources), 3) * 13.3
    score += sources_score
    
    # Longueur de la réponse (30 points max)
    answer_length = len(answer.split())
    if answer_length > 100:
        score += 30
    elif answer_length > 50:
        score += 20
    elif answer_length > 20:
        score += 10
    
    # Mots de certitude vs incertitude (30 points max)
    certainty_words = ['selon', 'indique', 'précise', 'mentionne', 'confirme']
    uncertainty_words = ['peut-être', 'probablement', 'ne sais pas', 'ne trouve pas', 'incertain']
    
    certainty_count = sum(1 for word in certainty_words if word in answer.lower())
    uncertainty_count = sum(1 for word in uncertainty_words if word in answer.lower())
    
    if uncertainty_count > 0:
        score += 5  # Faible score si incertitude
    else:
        score += min(certainty_count * 10, 30)
    
    return min(int(score), 100)
