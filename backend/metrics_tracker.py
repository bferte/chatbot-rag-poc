import time
import json
from typing import Dict, List, Any
from datetime import datetime
from collections import defaultdict
import threading

class MetricsTracker:
    """Suivi des métriques et KPIs du système RAG"""
    
    def __init__(self, metrics_file: str = "metrics.json"):
        self.metrics_file = metrics_file
        self.current_queries = {}  # Requêtes en cours
        self.lock = threading.Lock()
        
        # Charger les métriques historiques
        self.metrics = self._load_metrics()
    
    def _load_metrics(self) -> Dict:
        """Charge les métriques depuis le fichier"""
        try:
            with open(self.metrics_file, 'r') as f:
                return json.load(f)
        except:
            return {
                'queries': [],
                'stats': {
                    'total_queries': 0,
                    'total_response_time': 0,
                    'total_tokens': 0,
                    'avg_confidence': 0,
                    'success_rate': 100
                }
            }
    
    def _save_metrics(self):
        """Sauvegarde les métriques"""
        try:
            # Garder seulement les 1000 dernières requêtes
            if len(self.metrics['queries']) > 1000:
                self.metrics['queries'] = self.metrics['queries'][-1000:]
            
            with open(self.metrics_file, 'w') as f:
                json.dump(self.metrics, f, indent=2)
        except Exception as e:
            print(f"Erreur sauvegarde métriques: {e}")
    
    def start_query(self, query_id: str, question: str) -> None:
        """Démarre le tracking d'une requête"""
        with self.lock:
            self.current_queries[query_id] = {
                'question': question,
                'start_time': time.time(),
                'timestamp': datetime.now().isoformat()
            }
    
    def end_query(self, 
                  query_id: str,
                  answer: str,
                  sources: List[str],
                  method: str = 'standard',
                  tokens_used: int = 0,
                  confidence: float = 0.0,
                  error: str = None) -> Dict[str, Any]:
        """
        Termine le tracking d'une requête et calcule les KPIs
        
        Returns:
            Dict avec tous les KPIs de la requête
        """
        with self.lock:
            if query_id not in self.current_queries:
                return {}
            
            query_data = self.current_queries.pop(query_id)
            end_time = time.time()
            response_time = end_time - query_data['start_time']
            
            # Calculer les KPIs
            kpis = {
                'query_id': query_id,
                'question': query_data['question'],
                'answer': answer,
                'sources': sources,
                'timestamp': query_data['timestamp'],
                
                # KPIs temporels
                'response_time_ms': round(response_time * 1000, 2),
                'response_time_category': self._categorize_response_time(response_time),
                
                # KPIs de qualité
                'confidence_score': round(confidence, 2),
                'confidence_level': self._categorize_confidence(confidence),
                'num_sources': len(sources),
                'has_sources': len(sources) > 0,
                
                # KPIs de coût
                'tokens_used': tokens_used,
                'estimated_cost': self._estimate_cost(tokens_used),
                
                # Métadonnées
                'method': method,
                'success': error is None,
                'error': error,
                'answer_length': len(answer),
                'answer_words': len(answer.split())
            }
            
            # Ajouter aux métriques
            self.metrics['queries'].append(kpis)
            
            # Mettre à jour les stats globales
            self._update_global_stats(kpis)
            
            # Sauvegarder
            self._save_metrics()
            
            return kpis
    
    def _categorize_response_time(self, seconds: float) -> str:
        """Catégorise le temps de réponse"""
        if seconds < 1:
            return 'excellent'
        elif seconds < 3:
            return 'bon'
        elif seconds < 10:
            return 'acceptable'
        else:
            return 'lent'
    
    def _categorize_confidence(self, confidence: float) -> str:
        """Catégorise le score de confiance"""
        if confidence >= 0.8:
            return 'très_fiable'
        elif confidence >= 0.6:
            return 'fiable'
        elif confidence >= 0.4:
            return 'incertain'
        else:
            return 'peu_fiable'
    
    def _estimate_cost(self, tokens: int) -> float:
        """Estime le coût (en centimes) - gratuit pour Ollama mais utile pour tracking"""
        # Ollama est gratuit mais on peut tracker l'équivalent
        # Prix équivalent OpenAI pour comparaison
        cost_per_1k_tokens = 0.0  # Gratuit avec Ollama
        return round(tokens / 1000 * cost_per_1k_tokens, 4)
    
    def _update_global_stats(self, kpi: Dict[str, Any]):
        """Met à jour les statistiques globales"""
        stats = self.metrics['stats']
        
        stats['total_queries'] += 1
        stats['total_response_time'] += kpi['response_time_ms']
        stats['total_tokens'] += kpi['tokens_used']
        
        # Moyenne de confiance
        total = stats['total_queries']
        current_avg = stats['avg_confidence']
        new_confidence = kpi['confidence_score']
        stats['avg_confidence'] = round(
            (current_avg * (total - 1) + new_confidence) / total, 
            2
        )
        
        # Taux de succès
        successes = sum(1 for q in self.metrics['queries'] if q['success'])
        stats['success_rate'] = round(successes / total * 100, 1)
    
    def get_kpis_summary(self, last_n: int = 100) -> Dict[str, Any]:
        """Retourne un résumé des KPIs sur les N dernières requêtes"""
        queries = self.metrics['queries'][-last_n:] if last_n else self.metrics['queries']
        
        if not queries:
            return {
                'total_queries': 0,
                'avg_response_time': 0,
                'avg_confidence': 0,
                'total_tokens': 0,
                'success_rate': 100
            }
        
        total = len(queries)
        
        return {
            'total_queries': total,
            'avg_response_time_ms': round(
                sum(q['response_time_ms'] for q in queries) / total, 2
            ),
            'min_response_time_ms': min(q['response_time_ms'] for q in queries),
            'max_response_time_ms': max(q['response_time_ms'] for q in queries),
            'avg_confidence': round(
                sum(q['confidence_score'] for q in queries) / total, 2
            ),
            'total_tokens': sum(q['tokens_used'] for q in queries),
            'avg_tokens_per_query': round(
                sum(q['tokens_used'] for q in queries) / total, 1
            ),
            'success_rate': round(
                sum(1 for q in queries if q['success']) / total * 100, 1
            ),
            'avg_sources_per_query': round(
                sum(q['num_sources'] for q in queries) / total, 1
            ),
            'response_time_distribution': self._get_response_time_distribution(queries),
            'confidence_distribution': self._get_confidence_distribution(queries)
        }
    
    def _get_response_time_distribution(self, queries: List[Dict]) -> Dict[str, int]:
        """Distribution des temps de réponse"""
        distribution = defaultdict(int)
        for q in queries:
            distribution[q['response_time_category']] += 1
        return dict(distribution)
    
    def _get_confidence_distribution(self, queries: List[Dict]) -> Dict[str, int]:
        """Distribution des niveaux de confiance"""
        distribution = defaultdict(int)
        for q in queries:
            distribution[q['confidence_level']] += 1
        return dict(distribution)
    
    def get_recent_queries(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Retourne les N dernières requêtes avec leurs KPIs"""
        queries = self.metrics['queries'][-limit:]
        return sorted(queries, key=lambda x: x['timestamp'], reverse=True)
    
    def get_query_by_id(self, query_id: str) -> Dict[str, Any]:
        """Retourne les détails d'une requête spécifique"""
        for query in self.metrics['queries']:
            if query['query_id'] == query_id:
                return query
        return {}
    
    def get_performance_trends(self, periods: int = 10) -> Dict[str, List]:
        """
        Retourne les tendances de performance
        Divise les requêtes en N périodes et calcule les moyennes
        """
        queries = self.metrics['queries']
        if not queries:
            return {}
        
        total = len(queries)
        period_size = max(total // periods, 1)
        
        trends = {
            'response_times': [],
            'confidence_scores': [],
            'tokens_used': [],
            'success_rates': []
        }
        
        for i in range(0, total, period_size):
            period_queries = queries[i:i+period_size]
            if not period_queries:
                continue
            
            trends['response_times'].append(
                round(sum(q['response_time_ms'] for q in period_queries) / len(period_queries), 2)
            )
            trends['confidence_scores'].append(
                round(sum(q['confidence_score'] for q in period_queries) / len(period_queries), 2)
            )
            trends['tokens_used'].append(
                sum(q['tokens_used'] for q in period_queries)
            )
            trends['success_rates'].append(
                round(sum(1 for q in period_queries if q['success']) / len(period_queries) * 100, 1)
            )
        
        return trends
    
    def clear_metrics(self) -> bool:
        """Efface toutes les métriques"""
        self.metrics = {
            'queries': [],
            'stats': {
                'total_queries': 0,
                'total_response_time': 0,
                'total_tokens': 0,
                'avg_confidence': 0,
                'success_rate': 100
            }
        }
        self._save_metrics()
        return True
