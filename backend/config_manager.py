import json
import os
from typing import Dict, Any
from datetime import datetime

class ConfigManager:
    """Gestionnaire de configuration pour le système RAG"""
    
    def __init__(self, config_file: str = "rag_config.json"):
        self.config_file = config_file
        self.default_config = {
            # Paramètres de chunking
            "chunking": {
                "chunk_size": 500,
                "chunk_overlap": 50,
                "strategy": "fixed",  # fixed, semantic, sentence
                "min_chunk_size": 100,
                "max_chunk_size": 1000
            },
            
            # Paramètres de recherche
            "search": {
                "n_results": 3,
                "similarity_threshold": 0.5,
                "search_type": "similarity",  # similarity, mmr, hybrid
                "rerank": False
            },
            
            # Paramètres d'embeddings
            "embeddings": {
                "model": "paraphrase-multilingual-MiniLM-L12-v2",
                "dimension": 384,
                "normalize": True
            },
            
            # Paramètres LLM
            "llm": {
                "model": "llama3.2",
                "temperature": 0.1,
                "max_tokens": 1000,
                "top_p": 0.9,
                "timeout": 60
            },
            
            # Paramètres de détection intelligente
            "detection": {
                "enabled": True,
                "text_density_threshold": 0.3,
                "visual_complexity_threshold": 0.5,
                "min_text_length": 100,
                "prefer_vision_for_complex": True
            },
            
            # Paramètres de qualité
            "quality": {
                "min_confidence": 0.6,
                "enable_citations": True,
                "enable_fact_checking": False,
                "language": "fr"
            },
            
            # Métadonnées
            "metadata": {
                "last_updated": None,
                "version": "2.0",
                "total_documents": 0
            }
        }
        
        self.config = self.load_config()
    
    def load_config(self) -> Dict[str, Any]:
        """Charge la configuration depuis le fichier"""
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r') as f:
                    loaded = json.load(f)
                    # Merge avec config par défaut pour les nouvelles clés
                    return self._merge_configs(self.default_config, loaded)
            except Exception as e:
                print(f"Erreur chargement config: {e}, utilisation valeurs par défaut")
                return self.default_config.copy()
        return self.default_config.copy()
    
    def save_config(self) -> bool:
        """Sauvegarde la configuration dans le fichier"""
        try:
            self.config['metadata']['last_updated'] = datetime.now().isoformat()
            with open(self.config_file, 'w') as f:
                json.dump(self.config, f, indent=2)
            return True
        except Exception as e:
            print(f"Erreur sauvegarde config: {e}")
            return False
    
    def get(self, section: str, key: str = None) -> Any:
        """Récupère une valeur de config"""
        if key:
            return self.config.get(section, {}).get(key)
        return self.config.get(section, {})
    
    def set(self, section: str, key: str, value: Any) -> bool:
        """Modifie une valeur de config"""
        if section not in self.config:
            self.config[section] = {}
        self.config[section][key] = value
        return self.save_config()
    
    def update_section(self, section: str, values: Dict[str, Any]) -> bool:
        """Met à jour une section entière"""
        if section not in self.config:
            self.config[section] = {}
        self.config[section].update(values)
        return self.save_config()
    
    def reset_to_default(self) -> bool:
        """Réinitialise aux valeurs par défaut"""
        self.config = self.default_config.copy()
        return self.save_config()
    
    def get_all(self) -> Dict[str, Any]:
        """Retourne toute la configuration"""
        return self.config.copy()
    
    def _merge_configs(self, default: Dict, loaded: Dict) -> Dict:
        """Merge deux configs en préservant les nouvelles clés"""
        result = default.copy()
        for key, value in loaded.items():
            if key in result and isinstance(result[key], dict) and isinstance(value, dict):
                result[key] = self._merge_configs(result[key], value)
            else:
                result[key] = value
        return result
    
    def validate_config(self) -> Dict[str, Any]:
        """Valide la configuration et retourne les erreurs"""
        errors = {}
        
        # Validation chunking
        chunk_size = self.get('chunking', 'chunk_size')
        chunk_overlap = self.get('chunking', 'chunk_overlap')
        
        if chunk_size < 100 or chunk_size > 2000:
            errors['chunk_size'] = "Doit être entre 100 et 2000"
        
        if chunk_overlap >= chunk_size:
            errors['chunk_overlap'] = "Doit être inférieur à chunk_size"
        
        if chunk_overlap < 0:
            errors['chunk_overlap'] = "Doit être positif"
        
        # Validation search
        n_results = self.get('search', 'n_results')
        if n_results < 1 or n_results > 20:
            errors['n_results'] = "Doit être entre 1 et 20"
        
        similarity_threshold = self.get('search', 'similarity_threshold')
        if similarity_threshold < 0 or similarity_threshold > 1:
            errors['similarity_threshold'] = "Doit être entre 0 et 1"
        
        # Validation LLM
        temperature = self.get('llm', 'temperature')
        if temperature < 0 or temperature > 2:
            errors['temperature'] = "Doit être entre 0 et 2"
        
        return {
            'valid': len(errors) == 0,
            'errors': errors
        }
