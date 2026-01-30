#!/usr/bin/env python3
"""
Script de test pour la détection intelligente de contenu
Usage: python test_detection.py <chemin_image>
"""

import sys
import os
from pathlib import Path

# Ajouter le dossier backend au path
sys.path.insert(0, str(Path(__file__).parent / 'backend'))

from content_detector import ContentDetector
from PIL import Image

def print_separator():
    print("=" * 80)

def print_analysis(result):
    """Affiche les résultats de l'analyse de manière formatée"""
    print_separator()
    print("📊 RÉSULTATS DE L'ANALYSE")
    print_separator()
    
    # Méthode recommandée
    method_icons = {
        'ocr': '📄',
        'vision': '🖼️',
        'hybrid': '🔀'
    }
    icon = method_icons.get(result['method'], '❓')
    
    print(f"\n{icon} Méthode recommandée: {result['method'].upper()}")
    print(f"📈 Confiance: {result['confidence']:.1%}")
    print(f"💡 Raison: {result['recommendation']}")
    
    # Métriques détaillées
    if 'metrics' in result:
        print("\n📋 Métriques détaillées:")
        metrics = result['metrics']
        
        if 'text_density' in metrics:
            density = metrics['text_density'] * 100
            print(f"   • Densité de texte: {density:.1f}%")
            print(f"     {'▓' * int(density / 5)}{'░' * (20 - int(density / 5))}")
        
        if 'visual_complexity' in metrics:
            complexity = metrics['visual_complexity'] * 100
            print(f"   • Complexité visuelle: {complexity:.1f}%")
            print(f"     {'▓' * int(complexity / 5)}{'░' * (20 - int(complexity / 5))}")
        
        if 'estimated_text_length' in metrics:
            text_len = metrics['estimated_text_length']
            print(f"   • Longueur texte estimée: {text_len} caractères")
        
        if 'has_structured_layout' in metrics:
            layout = "Oui ✓" if metrics['has_structured_layout'] else "Non ✗"
            print(f"   • Structure détectée: {layout}")
        
        if 'image_size' in metrics:
            size = metrics['image_size']
            print(f"   • Dimensions: {size[0]}x{size[1]} pixels")
        
        if 'image_mode' in metrics:
            print(f"   • Mode couleur: {metrics['image_mode']}")
    
    print_separator()

def test_image(image_path):
    """Teste la détection sur une image"""
    
    if not os.path.exists(image_path):
        print(f"❌ Erreur: Le fichier '{image_path}' n'existe pas")
        return
    
    print(f"\n🔍 Analyse de: {image_path}")
    
    # Afficher des infos sur l'image
    try:
        img = Image.open(image_path)
        print(f"   Format: {img.format}")
        print(f"   Taille: {img.size[0]}x{img.size[1]} pixels")
        print(f"   Mode: {img.mode}")
        file_size = os.path.getsize(image_path) / 1024
        print(f"   Poids: {file_size:.1f} KB")
    except Exception as e:
        print(f"   Erreur lecture image: {e}")
    
    # Analyser
    detector = ContentDetector()
    
    print("\n⏳ Analyse en cours...")
    result = detector.analyze_content(image_path)
    
    # Afficher les résultats
    print_analysis(result)
    
    # Vérifier LLaVA
    print("\n🔧 Configuration:")
    llava_available = detector.check_llava_available()
    if llava_available:
        print("   ✅ LLaVA est disponible")
    else:
        print("   ⚠️  LLaVA n'est pas installé")
        print("      Pour l'installer: ollama pull llava")
    
    # Recommandations
    print("\n💡 Recommandations:")
    if result['method'] == 'ocr':
        print("   • Tesseract OCR sera utilisé")
        print("   • Rapide et précis pour le texte")
        print("   • Temps estimé: 1-3 secondes")
    elif result['method'] == 'vision':
        if llava_available:
            print("   • LLaVA Vision sera utilisé")
            print("   • Comprend le contexte visuel")
            print("   • Temps estimé: 10-30 secondes")
        else:
            print("   • LLaVA recommandé mais non disponible")
            print("   • Fallback sur OCR standard")
            print("   • Installez LLaVA pour de meilleurs résultats")
    elif result['method'] == 'hybrid':
        if llava_available:
            print("   • Mode hybride: OCR + Vision")
            print("   • Meilleur des deux mondes")
            print("   • Temps estimé: 15-35 secondes")
        else:
            print("   • Mode hybride recommandé mais LLaVA manquant")
            print("   • Fallback sur OCR uniquement")

def main():
    print_separator()
    print("🧠 TEST DE DÉTECTION INTELLIGENTE DE CONTENU")
    print_separator()
    
    if len(sys.argv) < 2:
        print("\nUsage: python test_detection.py <chemin_image>")
        print("\nExemple:")
        print("  python test_detection.py facture.png")
        print("  python test_detection.py photo_produit.jpg")
        print("  python test_detection.py infographie.pdf")
        print("\nFormats supportés: PNG, JPG, JPEG, PDF, GIF, BMP, TIFF")
        sys.exit(1)
    
    image_path = sys.argv[1]
    test_image(image_path)
    
    print("\n✨ Test terminé !")

if __name__ == "__main__":
    main()
