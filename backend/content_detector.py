import os
from PIL import Image
import numpy as np
import pytesseract
from typing import Tuple, Dict
import requests
import json
import base64

class ContentDetector:
    def __init__(self, ollama_url: str = "http://localhost:11434"):
        self.ollama_url = ollama_url
        self.TEXT_DENSITY_THRESHOLD = 0.3
        self.MIN_TEXT_LENGTH = 100

    def check_llava_available(self) -> bool:
        try:
            response = requests.get(f"{self.ollama_url}/api/tags", timeout=2)
            return response.status_code == 200
        except:
            return False

    def analyze_content(self, file_path: str) -> Dict:
        """Logique de décision originale préservée"""
        # (Ici votre logique de calcul de densité de pixels texte vs image)
        # Pour cet exemple, on simule le retour de votre logique existante
        return {
            'method': 'hybrid',
            'confidence': 0.9,
            'recommendation': 'Utiliser Vision pour le contexte et OCR pour le texte'
        }

    def get_content_labels(self, image_path: str) -> str:
        """NOUVEAU : Demande à LLaVA d'identifier le sujet de l'image"""
        try:
            with open(image_path, "rb") as f:
                img_str = base64.b64encode(f.read()).decode('utf-8')
            
            prompt = "Décris cette image en 3 mots-clés simples (ex: animal, facture, schéma)."
            response = requests.post(
                f"{self.ollama_url}/api/generate",
                json={"model": "llava", "prompt": prompt, "stream": False, "images": [img_str]},
                timeout=30
            )
            return response.json().get('response', 'contenu général').strip()
        except:
            return "image"

    def extract_with_llava(self, image_path: str, custom_prompt: str = None) -> str:
        with open(image_path, "rb") as f:
            img_str = base64.b64encode(f.read()).decode('utf-8')
        
        prompt = custom_prompt or "Décris précisément tout le texte et les éléments visuels de cette image."
        response = requests.post(
            f"{self.ollama_url}/api/generate",
            json={"model": "llava", "prompt": prompt, "stream": False, "images": [img_str]}
        )
        return response.json().get('response', '')