#!/usr/bin/env python3
"""
Script de diagnostic pour le système RAG
Vérifie toutes les dépendances et configurations
"""

import sys
import subprocess
import os

def print_section(title):
    print("\n" + "="*60)
    print(f"  {title}")
    print("="*60)

def check_command(cmd, name):
    """Vérifie qu'une commande est disponible"""
    try:
        result = subprocess.run([cmd, '--version'], 
                              capture_output=True, 
                              text=True, 
                              timeout=5)
        if result.returncode == 0:
            version = result.stdout.split('\n')[0]
            print(f"✅ {name}: {version}")
            return True
        else:
            print(f"❌ {name}: Commande trouvée mais erreur")
            return False
    except FileNotFoundError:
        print(f"❌ {name}: Non installé")
        return False
    except Exception as e:
        print(f"⚠️  {name}: Erreur - {e}")
        return False

def check_python_package(package_name, import_name=None):
    """Vérifie qu'un package Python est installé"""
    if import_name is None:
        import_name = package_name
    
    try:
        __import__(import_name)
        # Essayer d'obtenir la version
        try:
            import importlib.metadata
            version = importlib.metadata.version(package_name)
            print(f"✅ {package_name}: v{version}")
        except:
            print(f"✅ {package_name}: Installé")
        return True
    except ImportError:
        print(f"❌ {package_name}: Non installé")
        return False

def check_service(url, name):
    """Vérifie qu'un service est accessible"""
    try:
        import requests
        response = requests.get(url, timeout=3)
        if response.status_code == 200:
            print(f"✅ {name}: Accessible sur {url}")
            return True
        else:
            print(f"⚠️  {name}: Réponse {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ {name}: Non accessible - {e}")
        return False

def check_tesseract_langs():
    """Vérifie les langues Tesseract installées"""
    try:
        result = subprocess.run(['tesseract', '--list-langs'],
                              capture_output=True,
                              text=True,
                              timeout=5)
        if result.returncode == 0:
            langs = result.stdout.strip().split('\n')[1:]  # Skip first line
            print(f"   Langues disponibles: {', '.join(langs)}")
            
            required = ['fra', 'eng']
            missing = [l for l in required if l not in langs]
            
            if missing:
                print(f"   ⚠️  Langues manquantes recommandées: {', '.join(missing)}")
                return False
            return True
        return False
    except Exception as e:
        print(f"   ⚠️  Impossible de vérifier les langues: {e}")
        return False

def check_ollama_models():
    """Vérifie les modèles Ollama installés"""
    try:
        result = subprocess.run(['ollama', 'list'],
                              capture_output=True,
                              text=True,
                              timeout=5)
        if result.returncode == 0:
            lines = result.stdout.strip().split('\n')[1:]  # Skip header
            models = [line.split()[0] for line in lines if line]
            
            print(f"   Modèles installés:")
            for model in models:
                print(f"      • {model}")
            
            # Vérifier les modèles requis
            has_llm = any('llama' in m.lower() or 'mistral' in m.lower() for m in models)
            has_vision = any('llava' in m.lower() for m in models)
            
            if not has_llm:
                print(f"   ⚠️  Aucun modèle LLM trouvé (llama3.2, mistral, etc.)")
                print(f"      Installez avec: ollama pull llama3.2")
                return False
            
            if not has_vision:
                print(f"   ℹ️  LLaVA non installé (détection intelligente limitée)")
                print(f"      Pour l'installer: ollama pull llava")
            
            return has_llm
        return False
    except Exception as e:
        print(f"   ⚠️  Impossible de lister les modèles: {e}")
        return False

def check_file_permissions():
    """Vérifie les permissions de fichiers"""
    test_file = '/tmp/rag_test.txt'
    try:
        with open(test_file, 'w') as f:
            f.write('test')
        os.remove(test_file)
        print(f"✅ Permissions /tmp: OK")
        return True
    except Exception as e:
        print(f"❌ Permissions /tmp: Erreur - {e}")
        return False

def main():
    print("╔" + "="*58 + "╗")
    print("║" + " "*15 + "DIAGNOSTIC SYSTÈME RAG" + " "*21 + "║")
    print("╚" + "="*58 + "╝")
    
    all_ok = True
    
    # Vérifier Python
    print_section("Python")
    python_version = sys.version.split()[0]
    print(f"✅ Python: v{python_version}")
    
    if sys.version_info < (3, 9):
        print(f"⚠️  Python 3.9+ recommandé (vous avez {python_version})")
        all_ok = False
    
    # Vérifier commandes système
    print_section("Commandes Système")
    commands = [
        ('python3', 'Python 3'),
        ('pip', 'Pip'),
        ('ollama', 'Ollama'),
        ('tesseract', 'Tesseract OCR'),
    ]
    
    for cmd, name in commands:
        if not check_command(cmd, name):
            all_ok = False
    
    # Vérifier Tesseract langues
    if check_command('tesseract', 'Tesseract OCR'):
        if not check_tesseract_langs():
            all_ok = False
    
    # Vérifier packages Python critiques
    print_section("Packages Python")
    packages = [
        ('fastapi', 'fastapi'),
        ('uvicorn', 'uvicorn'),
        ('chromadb', 'chromadb'),
        ('sentence-transformers', 'sentence_transformers'),
        ('torch', 'torch'),
        ('Pillow', 'PIL'),
        ('pytesseract', 'pytesseract'),
        ('numpy', 'numpy'),
        ('requests', 'requests'),
        ('beautifulsoup4', 'bs4'),
        ('PyPDF2', 'PyPDF2'),
        ('python-docx', 'docx'),
    ]
    
    for package, import_name in packages:
        if not check_python_package(package, import_name):
            all_ok = False
    
    # Vérifier services
    print_section("Services")
    
    if not check_service('http://localhost:11434/api/tags', 'Ollama'):
        print("   💡 Démarrez avec: ollama serve")
        all_ok = False
    else:
        check_ollama_models()
    
    if not check_service('http://localhost:8000', 'Backend RAG'):
        print("   💡 Démarrez avec: cd backend && python app.py")
    
    # Vérifier permissions
    print_section("Permissions")
    if not check_file_permissions():
        all_ok = False
    
    # Résumé
    print_section("RÉSUMÉ")
    
    if all_ok:
        print("\n✅ Tous les composants critiques sont OK!")
        print("\n🚀 Vous pouvez démarrer le système:")
        print("   ./start.sh (Linux/Mac)")
        print("   start.bat (Windows)")
    else:
        print("\n⚠️  Certains composants ont des problèmes.")
        print("\n📖 Consultez:")
        print("   • INSTALL.md - Guide d'installation")
        print("   • DEBUG_GUIDE.md - Guide de débogage")
        print("   • TROUBLESHOOTING.md - Problèmes courants")
    
    print("\n" + "="*60)
    
    return 0 if all_ok else 1

if __name__ == "__main__":
    sys.exit(main())
