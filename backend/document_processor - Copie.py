import os
from typing import Optional, Dict
from bs4 import BeautifulSoup
import PyPDF2
from docx import Document
import pytesseract
from PIL import Image
from content_detector import ContentDetector

class DocumentProcessor:
    """Traite différents types de documents et extrait le texte avec détection intelligente"""
    
    def __init__(self):
        self.detector = ContentDetector()
        self.extraction_stats = {
            'ocr_count': 0,
            'vision_count': 0,
            'hybrid_count': 0
        }
    
    def process_file(self, file_path: str) -> Dict:
        """
        Point d'entrée principal pour traiter un fichier
        Retourne: {
            'text': str,
            'method': str,
            'analysis': dict
        }
        """
        _, ext = os.path.splitext(file_path.lower())
        
        if ext == '.pdf':
            return self.process_pdf(file_path)
        elif ext in ['.docx', '.doc']:
            return self.process_docx(file_path)
        elif ext in ['.html', '.htm']:
            return self.process_html(file_path)
        elif ext in ['.txt']:
            return self.process_txt(file_path)
        elif ext in ['.png', '.jpg', '.jpeg', '.gif', '.bmp', '.tiff']:
            return self.process_image_intelligent(file_path)
        else:
            raise ValueError(f"Format de fichier non supporté: {ext}")
    
    def process_image_intelligent(self, file_path: str) -> Dict:
        """
        Traite une image avec détection intelligente du meilleur outil
        """
        try:
            print(f"🖼️  Traitement de l'image: {file_path}")
            
            # Vérifier que le fichier existe
            if not os.path.exists(file_path):
                raise FileNotFoundError(f"Fichier introuvable: {file_path}")
            
            # 1. Analyser le contenu pour décider de la méthode
            print(f"   Analyse du contenu...")
            analysis = self.detector.analyze_content(file_path)
            method = analysis['method']
            
            print(f"📊 Analyse de l'image: {os.path.basename(file_path)}")
            print(f"   Méthode recommandée: {method.upper()}")
            print(f"   Confiance: {analysis['confidence']:.0%}")
            print(f"   Raison: {analysis['recommendation']}")
            
            # 2. Extraire selon la méthode choisie
            text = ""
            
            if method == 'ocr':
                print(f"   📄 Extraction avec Tesseract OCR...")
                text = self._extract_with_ocr(file_path)
                self.extraction_stats['ocr_count'] += 1
                
            elif method == 'vision':
                # Vérifier si LLaVA est disponible
                if self.detector.check_llava_available():
                    print(f"   🖼️  Extraction avec LLaVA Vision...")
                    text = self.detector.extract_with_llava(file_path)
                    self.extraction_stats['vision_count'] += 1
                else:
                    print("⚠️  LLaVA non disponible, fallback sur OCR")
                    print("   Pour installer: ollama pull llava")
                    text = self._extract_with_ocr(file_path)
                    method = 'ocr (fallback)'
                    self.extraction_stats['ocr_count'] += 1
                    
            elif method == 'hybrid':
                # Vérifier si LLaVA est disponible
                if self.detector.check_llava_available():
                    print(f"   🔀 Extraction en mode hybride (OCR + Vision)...")
                    text = self.detector.extract_with_hybrid(file_path)
                    self.extraction_stats['hybrid_count'] += 1
                else:
                    print("⚠️  LLaVA non disponible pour mode hybride, fallback sur OCR")
                    print("   Pour installer: ollama pull llava")
                    text = self._extract_with_ocr(file_path)
                    method = 'ocr (fallback)'
                    self.extraction_stats['ocr_count'] += 1
            
            else:
                # Fallback par défaut
                print(f"   ⚠️  Méthode inconnue, utilisation OCR par défaut")
                text = self._extract_with_ocr(file_path)
                self.extraction_stats['ocr_count'] += 1
            
            if not text or len(text.strip()) < 10:
                print(f"   ⚠️  Peu ou pas de texte extrait ({len(text)} caractères)")
            else:
                print(f"   ✅ Texte extrait: {len(text)} caractères")
            
            return {
                'text': text,
                'method': method,
                'analysis': analysis
            }
            
        except Exception as e:
            print(f"❌ Erreur traitement image: {e}")
            import traceback
            traceback.print_exc()
            
            # Fallback sur OCR en cas d'erreur
            try:
                print(f"   Tentative fallback sur OCR simple...")
                text = self._extract_with_ocr(file_path)
                return {
                    'text': text,
                    'method': 'ocr (error fallback)',
                    'analysis': {'error': str(e)}
                }
            except Exception as e2:
                print(f"❌ Échec du fallback OCR: {e2}")
                raise Exception(f"Impossible de traiter l'image: {str(e)}")
    
    def _extract_with_ocr(self, file_path: str) -> str:
        """Extraction simple avec Tesseract OCR"""
        try:
            from PIL import Image
            import pytesseract
            
            print(f"   Ouverture de l'image avec PIL...")
            image = Image.open(file_path)
            
            print(f"   Mode image: {image.mode}, Taille: {image.size}")
            
            # Convertir en RGB si nécessaire
            if image.mode not in ('RGB', 'L'):
                print(f"   Conversion de {image.mode} vers RGB...")
                image = image.convert('RGB')
            
            print(f"   Extraction du texte avec Tesseract...")
            text = pytesseract.image_to_string(image, lang='fra+eng')
            
            if not text or len(text.strip()) < 5:
                print(f"   ⚠️  Tesseract n'a extrait aucun texte significatif")
                # Essayer sans langue spécifique
                print(f"   Nouvelle tentative sans langue spécifique...")
                text = pytesseract.image_to_string(image)
            
            return text.strip()
            
        except pytesseract.TesseractNotFoundError:
            error_msg = """
❌ Tesseract OCR n'est pas installé ou non trouvé dans le PATH.

Pour l'installer:
• Ubuntu/Debian: sudo apt-get install tesseract-ocr tesseract-ocr-fra
• macOS: brew install tesseract tesseract-lang  
• Windows: Télécharger depuis https://github.com/UB-Mannheim/tesseract/wiki

Après installation, redémarrez le backend.
"""
            print(error_msg)
            raise Exception("Tesseract OCR non installé. Consultez les logs pour les instructions d'installation.")
            
        except Exception as e:
            print(f"❌ Erreur OCR: {e}")
            import traceback
            traceback.print_exc()
            raise Exception(f"Erreur lors de l'extraction OCR: {str(e)}")
    
    def process_pdf(self, file_path: str) -> Dict:
        """Extraire le texte d'un PDF avec détection intelligente"""
        # D'abord essayer l'extraction de texte natif
        text = ""
        try:
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"
        except Exception as e:
            print(f"Erreur extraction PDF native: {e}")
        
        # Si peu ou pas de texte, analyser comme image
        if len(text.strip()) < 100:
            print("📄 PDF basé sur des images détecté, conversion en images...")
            try:
                from pdf2image import convert_from_path
                images = convert_from_path(file_path, dpi=200)
                
                all_text = []
                for i, image in enumerate(images):
                    print(f"   Traitement page {i+1}/{len(images)}...")
                    # Sauvegarder temporairement
                    temp_image_path = f"/tmp/pdf_page_{i}.png"
                    image.save(temp_image_path)
                    
                    # Analyser avec détection intelligente
                    result = self.process_image_intelligent(temp_image_path)
                    all_text.append(f"=== PAGE {i+1} ===\n{result['text']}")
                    
                    # Nettoyer
                    os.remove(temp_image_path)
                
                return {
                    'text': "\n\n".join(all_text),
                    'method': 'pdf_as_images',
                    'analysis': {'pages': len(images)}
                }
                
            except ImportError:
                print("⚠️  pdf2image non disponible, installation:")
                print("   pip install pdf2image")
                print("   Et installer poppler:")
                print("   - Ubuntu: sudo apt-get install poppler-utils")
                print("   - Mac: brew install poppler")
                return {
                    'text': text.strip(),
                    'method': 'pdf_text_only',
                    'analysis': {}
                }
            except Exception as e:
                print(f"Erreur conversion PDF en images: {e}")
                return {
                    'text': text.strip(),
                    'method': 'pdf_text_only',
                    'analysis': {'error': str(e)}
                }
        
        return {
            'text': text.strip(),
            'method': 'pdf_native',
            'analysis': {}
        }
    
    def process_docx(self, file_path: str) -> Dict:
        """Extraire le texte d'un document Word"""
        try:
            doc = Document(file_path)
            text = "\n".join([paragraph.text for paragraph in doc.paragraphs])
            return {
                'text': text.strip(),
                'method': 'docx_native',
                'analysis': {}
            }
        except Exception as e:
            raise Exception(f"Erreur lors de la lecture du DOCX: {str(e)}")
    
    def process_html(self, file_path: str) -> Dict:
        """Extraire le texte d'un fichier HTML"""
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                soup = BeautifulSoup(file.read(), 'html.parser')
                
                # Supprimer les scripts et styles
                for script in soup(["script", "style"]):
                    script.decompose()
                
                # Extraire le texte
                text = soup.get_text()
                
                # Nettoyer les espaces multiples
                lines = (line.strip() for line in text.splitlines())
                chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
                text = '\n'.join(chunk for chunk in chunks if chunk)
                
                return {
                    'text': text,
                    'method': 'html_parser',
                    'analysis': {}
                }
        except Exception as e:
            raise Exception(f"Erreur lors de la lecture du HTML: {str(e)}")
    
    def process_txt(self, file_path: str) -> Dict:
        """Lire un fichier texte simple"""
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                return {
                    'text': file.read().strip(),
                    'method': 'text_file',
                    'analysis': {}
                }
        except Exception as e:
            raise Exception(f"Erreur lors de la lecture du TXT: {str(e)}")
    
    def process_image(self, file_path: str) -> str:
        """
        DEPRECATED: Utiliser process_image_intelligent à la place
        Méthode maintenue pour compatibilité
        """
        result = self.process_image_intelligent(file_path)
        return result['text']
    
    def get_stats(self) -> Dict:
        """Obtenir les statistiques d'extraction"""
        total = sum(self.extraction_stats.values())
        return {
            'total_extractions': total,
            'ocr_count': self.extraction_stats['ocr_count'],
            'vision_count': self.extraction_stats['vision_count'],
            'hybrid_count': self.extraction_stats['hybrid_count'],
            'llava_available': self.detector.check_llava_available()
        }
