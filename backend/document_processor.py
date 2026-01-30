import os
from typing import Dict
from content_detector import ContentDetector
import pytesseract
from PIL import Image

class DocumentProcessor:
    def __init__(self):
        self.detector = ContentDetector()
        self.extraction_stats = {'ocr_count': 0, 'vision_count': 0, 'hybrid_count': 0}

    def process_file(self, file_path: str) -> Dict:
        _, ext = os.path.splitext(file_path.lower())
        if ext in ['.png', '.jpg', '.jpeg']:
            return self.process_image_intelligent(file_path)
        # Ajoutez ici vos méthodes process_pdf, process_docx existantes
        return {"text": "Texte non extrait", "method": "none", "labels": "document"}

    def process_image_intelligent(self, file_path: str) -> Dict:
        print(f"🖼️ Analyse intelligente : {file_path}")
        analysis = self.detector.analyze_content(file_path)
        method = analysis['method']
        
        # 1. Identification du SUJET (Métadonnée clé)
        labels = "inconnu"
        if self.detector.check_llava_available():
            labels = self.detector.get_content_labels(file_path)

        # 2. Extraction du TEXTE selon votre logique originale
        text = ""
        if method == 'ocr':
            text = self._extract_ocr(file_path)
            self.extraction_stats['ocr_count'] += 1
        elif method in ['vision', 'hybrid']:
            if self.detector.check_llava_available():
                text = self.detector.extract_with_llava(file_path)
                self.extraction_stats['vision_count'] += 1
            else:
                text = self._extract_ocr(file_path)
                method = 'ocr_fallback'
        
        return {
            'text': text,
            'method': method,
            'labels': labels,
            'analysis': analysis
        }

    def _extract_ocr(self, file_path):
        return pytesseract.image_to_string(Image.open(file_path))

    def get_stats(self):
        return self.extraction_stats