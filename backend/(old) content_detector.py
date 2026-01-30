import os
from PIL import Image
import numpy as np
import pytesseract
from typing import Tuple, Dict
import requests
import json
import base64
from io import BytesIO

class ContentDetector:
    """
    Détecte automatiquement le type de contenu d'une image/PDF
    et choisit le meilleur outil (Tesseract OCR ou LLaVA Vision)
    """
    
    def __init__(self, ollama_url: str = "http://localhost:11434"):
        self.ollama_url = ollama_url
        
        # Seuils de décision
        self.TEXT_DENSITY_THRESHOLD = 0.3  # 30% de l'image contient du texte
        self.MIN_TEXT_LENGTH = 100  # Minimum de caractères pour considérer comme document texte
        self.VISUAL_COMPLEXITY_THRESHOLD = 0.5  # Complexité visuelle pour détecter photos/graphiques
    
    def analyze_content(self, file_path: str) -> Dict:
        """
        Analyse le contenu et décide quel outil utiliser
        
        Returns:
            {
                'method': 'ocr' | 'vision' | 'hybrid',
                'confidence': float (0-1),
                'metrics': {...},
                'recommendation': str
            }
        """
        try:
            _, ext = os.path.splitext(file_path.lower())
            
            if ext in ['.png', '.jpg', '.jpeg', '.gif', '.bmp', '.tiff']:
                return self._analyze_image(file_path)
            elif ext == '.pdf':
                return self._analyze_pdf(file_path)
            else:
                return {
                    'method': 'ocr',
                    'confidence': 1.0,
                    'metrics': {},
                    'recommendation': 'Format non supporté pour l\'analyse visuelle'
                }
        except Exception as e:
            print(f"⚠️  Erreur lors de l'analyse du contenu: {e}")
            import traceback
            traceback.print_exc()
            return {
                'method': 'ocr',
                'confidence': 0.5,
                'metrics': {'error': str(e)},
                'recommendation': f'Erreur lors de l\'analyse, utilisation OCR par défaut: {str(e)}'
            }
    
    def _analyze_image(self, image_path: str) -> Dict:
        """Analyse une image pour déterminer la meilleure méthode"""
        
        try:
            image = Image.open(image_path)
            
            # Calculer les métriques
            text_density = self._calculate_text_density(image)
            visual_complexity = self._calculate_visual_complexity(image)
            has_structured_layout = self._detect_structured_layout(image)
            
            # Essayer d'extraire du texte avec Tesseract pour évaluer la quantité
            sample_text = pytesseract.image_to_string(image)
            text_length = len(sample_text.strip())
            
            metrics = {
                'text_density': text_density,
                'visual_complexity': visual_complexity,
                'has_structured_layout': has_structured_layout,
                'estimated_text_length': text_length,
                'image_size': image.size,
                'image_mode': image.mode
            }
            
            # Décision basée sur les métriques
            method, confidence, recommendation = self._make_decision(metrics)
            
            return {
                'method': method,
                'confidence': confidence,
                'metrics': metrics,
                'recommendation': recommendation
            }
            
        except Exception as e:
            return {
                'method': 'ocr',
                'confidence': 0.5,
                'metrics': {'error': str(e)},
                'recommendation': f'Erreur lors de l\'analyse, utilisation OCR par défaut: {str(e)}'
            }
    
    def _analyze_pdf(self, pdf_path: str) -> Dict:
        """Analyse un PDF pour déterminer la meilleure méthode"""
        import PyPDF2
        from pdf2image import convert_from_path
        
        try:
            # Essayer d'extraire du texte directement
            with open(pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                text = ""
                for page in pdf_reader.pages[:3]:  # Analyser les 3 premières pages
                    text += page.extract_text()
            
            text_length = len(text.strip())
            
            # Si on a beaucoup de texte extractible, c'est un PDF texte
            if text_length > self.MIN_TEXT_LENGTH:
                return {
                    'method': 'ocr',
                    'confidence': 0.95,
                    'metrics': {
                        'extracted_text_length': text_length,
                        'pdf_type': 'text-based'
                    },
                    'recommendation': 'PDF avec texte extractible détecté - utilisation OCR standard'
                }
            
            # Sinon, convertir en image et analyser
            images = convert_from_path(pdf_path, first_page=1, last_page=1, dpi=150)
            if images:
                # Analyser la première page comme image
                result = self._analyze_image_object(images[0])
                result['metrics']['pdf_type'] = 'image-based'
                return result
            
            # Par défaut
            return {
                'method': 'vision',
                'confidence': 0.6,
                'metrics': {'pdf_type': 'unknown'},
                'recommendation': 'PDF complexe - utilisation du modèle vision recommandée'
            }
            
        except Exception as e:
            return {
                'method': 'ocr',
                'confidence': 0.5,
                'metrics': {'error': str(e)},
                'recommendation': f'Erreur lors de l\'analyse PDF: {str(e)}'
            }
    
    def _analyze_image_object(self, image: Image.Image) -> Dict:
        """Analyse un objet PIL Image"""
        text_density = self._calculate_text_density(image)
        visual_complexity = self._calculate_visual_complexity(image)
        has_structured_layout = self._detect_structured_layout(image)
        
        sample_text = pytesseract.image_to_string(image)
        text_length = len(sample_text.strip())
        
        metrics = {
            'text_density': text_density,
            'visual_complexity': visual_complexity,
            'has_structured_layout': has_structured_layout,
            'estimated_text_length': text_length
        }
        
        method, confidence, recommendation = self._make_decision(metrics)
        
        return {
            'method': method,
            'confidence': confidence,
            'metrics': metrics,
            'recommendation': recommendation
        }
    
    def _calculate_text_density(self, image: Image.Image) -> float:
        """
        Calcule la densité de texte dans l'image (0-1)
        Utilise la détection de contours et l'analyse de régions
        """
        try:
            # Convertir en niveaux de gris
            gray = image.convert('L')
            img_array = np.array(gray)
            
            # Détecter les zones de texte potentielles avec Tesseract
            data = pytesseract.image_to_data(image, output_type=pytesseract.Output.DICT)
            
            # Calculer la surface couverte par le texte détecté
            total_area = image.size[0] * image.size[1]
            text_area = 0
            
            for i, conf in enumerate(data['conf']):
                if int(conf) > 30:  # Confiance minimale
                    w = data['width'][i]
                    h = data['height'][i]
                    text_area += w * h
            
            density = text_area / total_area if total_area > 0 else 0
            return min(density, 1.0)
            
        except Exception as e:
            print(f"Erreur calcul text_density: {e}")
            return 0.0
    
    def _calculate_visual_complexity(self, image: Image.Image) -> float:
        """
        Calcule la complexité visuelle de l'image (0-1)
        Images avec photos, graphiques complexes = score élevé
        Documents simples en noir et blanc = score faible
        """
        try:
            # Convertir en RGB si nécessaire
            if image.mode != 'RGB':
                image = image.convert('RGB')
            
            img_array = np.array(image)
            
            # 1. Diversité des couleurs
            unique_colors = len(np.unique(img_array.reshape(-1, img_array.shape[2]), axis=0))
            max_colors = 256 * 256 * 256
            color_diversity = min(unique_colors / 10000, 1.0)  # Normaliser
            
            # 2. Gradient moyen (variations dans l'image)
            gray = np.array(image.convert('L'))
            gradient_x = np.abs(np.diff(gray, axis=1)).mean()
            gradient_y = np.abs(np.diff(gray, axis=0)).mean()
            gradient_score = min((gradient_x + gradient_y) / 100, 1.0)
            
            # 3. Variance des pixels
            variance = np.var(gray) / 1000
            variance_score = min(variance, 1.0)
            
            # Score combiné
            complexity = (color_diversity * 0.4 + gradient_score * 0.3 + variance_score * 0.3)
            return min(complexity, 1.0)
            
        except Exception as e:
            print(f"Erreur calcul complexity: {e}")
            return 0.5
    
    def _detect_structured_layout(self, image: Image.Image) -> bool:
        """
        Détecte si l'image a une mise en page structurée (tableaux, colonnes, etc.)
        """
        try:
            # Utiliser les données de layout de Tesseract
            data = pytesseract.image_to_data(image, output_type=pytesseract.Output.DICT)
            
            # Compter les blocs distincts
            blocks = set(data['block_num'])
            paragraphs = set(data['par_num'])
            
            # Si beaucoup de blocs/paragraphes organisés = document structuré
            has_structure = len(blocks) > 3 and len(paragraphs) > 5
            
            return has_structure
            
        except Exception as e:
            print(f"Erreur détection layout: {e}")
            return False
    
    def _make_decision(self, metrics: Dict) -> Tuple[str, float, str]:
        """
        Prend la décision finale sur la méthode à utiliser
        
        Returns:
            (method, confidence, recommendation)
        """
        text_density = metrics.get('text_density', 0)
        visual_complexity = metrics.get('visual_complexity', 0.5)
        text_length = metrics.get('estimated_text_length', 0)
        has_structure = metrics.get('has_structured_layout', False)
        
        # Cas 1: Document principalement textuel (facture, lettre, article scanné)
        if text_density > self.TEXT_DENSITY_THRESHOLD and text_length > self.MIN_TEXT_LENGTH:
            return (
                'ocr',
                0.9,
                '📄 Document à forte densité textuelle détecté - Tesseract OCR recommandé'
            )
        
        # Cas 2: Image avec peu de texte mais visuellement complexe (photo, infographie)
        if visual_complexity > self.VISUAL_COMPLEXITY_THRESHOLD and text_density < 0.2:
            return (
                'vision',
                0.85,
                '🖼️ Image complexe avec contenu visuel dominant - LLaVA Vision recommandé'
            )
        
        # Cas 3: Document hybride (infographie avec texte, diagramme annoté)
        if text_density > 0.1 and visual_complexity > 0.3:
            return (
                'hybrid',
                0.8,
                '🔀 Contenu hybride (texte + visuel) détecté - Approche combinée recommandée'
            )
        
        # Cas 4: Document structuré (tableau, formulaire)
        if has_structure:
            return (
                'ocr',
                0.85,
                '📊 Document structuré détecté - Tesseract OCR avec préservation de layout'
            )
        
        # Cas 5: Très peu de texte (logo, icône, design)
        if text_length < 50:
            return (
                'vision',
                0.75,
                '🎨 Peu de texte détecté - LLaVA Vision pour analyse contextuelle'
            )
        
        # Cas par défaut: utiliser vision pour être sûr
        return (
            'vision',
            0.6,
            '⚖️ Cas ambigu - LLaVA Vision recommandé par sécurité'
        )
    
    def check_llava_available(self) -> bool:
        """Vérifie si LLaVA est disponible dans Ollama"""
        try:
            response = requests.get(f"{self.ollama_url}/api/tags", timeout=5)
            if response.status_code == 200:
                models = response.json().get('models', [])
                return any('llava' in model.get('name', '').lower() for model in models)
            return False
        except Exception as e:
            print(f"Erreur vérification LLaVA: {e}")
            return False
    
    def image_to_base64(self, image_path: str) -> str:
        """Convertit une image en base64 pour LLaVA"""
        with open(image_path, 'rb') as image_file:
            return base64.b64encode(image_file.read()).decode('utf-8')
    
    def extract_with_llava(self, image_path: str, prompt: str = None) -> str:
        """
        Extrait le contenu d'une image avec LLaVA
        """
        if not self.check_llava_available():
            raise Exception("LLaVA n'est pas disponible. Installez-le avec: ollama pull llava")
        
        try:
            # Préparer l'image
            image_base64 = self.image_to_base64(image_path)
            
            # Prompt par défaut optimisé pour l'extraction
            if prompt is None:
                prompt = """Analyse cette image en détail et extrais tout le contenu pertinent:
- Si c'est un document texte, transcris tout le texte visible
- Si c'est une image avec du texte, décris l'image ET transcris le texte
- Si c'est une infographie, décris les éléments visuels ET le texte
- Si c'est un graphique, explique les données ET transcris les labels/légendes
- Si c'est une photo, décris la scène en détail

Sois précis et complet. Format ta réponse clairement."""
            
            # Appeler LLaVA via Ollama
            response = requests.post(
                f"{self.ollama_url}/api/generate",
                json={
                    "model": "llava",
                    "prompt": prompt,
                    "images": [image_base64],
                    "stream": False
                },
                timeout=120
            )
            
            if response.status_code == 200:
                result = response.json()
                return result.get('response', '')
            else:
                raise Exception(f"Erreur LLaVA: {response.status_code}")
                
        except Exception as e:
            raise Exception(f"Erreur extraction LLaVA: {str(e)}")
    
    def extract_with_hybrid(self, image_path: str) -> str:
        """
        Extraction hybride: combine OCR (texte précis) + Vision (contexte)
        """
        try:
            # 1. OCR pour le texte précis
            image = Image.open(image_path)
            ocr_text = pytesseract.image_to_string(image)
            
            # 2. LLaVA pour le contexte visuel
            vision_prompt = """Décris cette image en te concentrant sur:
1. La structure et mise en page globale
2. Les éléments visuels (graphiques, photos, illustrations)
3. Le contexte et la signification
Ne transcris PAS le texte (c'est déjà fait par OCR)."""
            
            vision_description = self.extract_with_llava(image_path, vision_prompt)
            
            # 3. Combiner les deux
            combined = f"""=== TEXTE EXTRAIT (OCR) ===
{ocr_text.strip()}

=== CONTEXTE VISUEL ===
{vision_description.strip()}
"""
            return combined
            
        except Exception as e:
            # Fallback sur OCR seul
            print(f"Erreur extraction hybride, fallback OCR: {e}")
            return pytesseract.image_to_string(Image.open(image_path))
