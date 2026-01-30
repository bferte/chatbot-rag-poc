#!/bin/bash

echo "════════════════════════════════════════════════════════════"
echo "🚀 Démarrage du Chatbot RAG POC"
echo "════════════════════════════════════════════════════════════"
echo ""

# Couleurs
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Fonction pour afficher les étapes
step() {
    echo -e "${BLUE}▶ $1${NC}"
}

success() {
    echo -e "${GREEN}✅ $1${NC}"
}

warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

error() {
    echo -e "${RED}❌ $1${NC}"
}

# Vérifier Python
step "Vérification de Python..."
if ! command -v python3 &> /dev/null; then
    error "Python 3 n'est pas installé"
    echo "Installez Python depuis: https://www.python.org/downloads/"
    exit 1
fi
PYTHON_VERSION=$(python3 --version | cut -d' ' -f2)
success "Python $PYTHON_VERSION détecté"

# Vérifier Ollama
step "Vérification d'Ollama..."
if ! command -v ollama &> /dev/null; then
    error "Ollama n'est pas installé"
    echo "Installez Ollama depuis: https://ollama.ai"
    exit 1
fi
success "Ollama détecté"

# Vérifier si Ollama est démarré
step "Vérification du service Ollama..."
if ! curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then
    warning "Ollama n'est pas démarré"
    echo "   Démarrage d'Ollama en arrière-plan..."
    ollama serve > /tmp/ollama.log 2>&1 &
    sleep 3
    
    if curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then
        success "Ollama démarré avec succès"
    else
        error "Impossible de démarrer Ollama"
        echo "   Vérifiez les logs: /tmp/ollama.log"
        exit 1
    fi
else
    success "Ollama est déjà en cours d'exécution"
fi

# Vérifier si le modèle est téléchargé
step "Vérification du modèle LLM..."
if ! ollama list | grep -q "llama3.2"; then
    warning "Le modèle llama3.2 n'est pas téléchargé"
    echo "   Téléchargement du modèle (peut prendre quelques minutes)..."
    ollama pull llama3.2
    if [ $? -eq 0 ]; then
        success "Modèle llama3.2 téléchargé"
    else
        error "Erreur lors du téléchargement du modèle"
        exit 1
    fi
else
    success "Modèle llama3.2 disponible"
fi

# Vérifier LLaVA (optionnel)
if ollama list | grep -q "llava"; then
    success "Modèle LLaVA disponible (détection intelligente activée)"
else
    warning "Modèle LLaVA non installé (détection intelligente limitée)"
    echo "   Pour l'installer: ollama pull llava"
fi

# Créer l'environnement virtuel si nécessaire
step "Vérification de l'environnement Python..."
if [ ! -d "backend/venv" ]; then
    warning "Création de l'environnement virtuel..."
    cd backend
    python3 -m venv venv
    source venv/bin/activate
    echo "   Installation des dépendances..."
    pip install -q -r requirements.txt
    if [ $? -eq 0 ]; then
        success "Dépendances installées"
    else
        error "Erreur lors de l'installation des dépendances"
        exit 1
    fi
    cd ..
else
    success "Environnement virtuel existant"
fi

# Vérifier Tesseract (optionnel)
if command -v tesseract &> /dev/null; then
    TESSERACT_VERSION=$(tesseract --version 2>&1 | head -n1 | cut -d' ' -f2)
    success "Tesseract $TESSERACT_VERSION détecté (OCR activé)"
else
    warning "Tesseract non installé (OCR limité pour les images)"
    echo "   Pour l'installer:"
    echo "   - Ubuntu: sudo apt-get install tesseract-ocr tesseract-ocr-fra"
    echo "   - macOS: brew install tesseract tesseract-lang"
fi

echo ""
echo "════════════════════════════════════════════════════════════"
step "Démarrage du backend..."
echo "════════════════════════════════════════════════════════════"
echo ""

# Activer l'environnement virtuel et démarrer le backend
cd backend
source venv/bin/activate
python app.py > /tmp/rag-backend.log 2>&1 &
BACKEND_PID=$!
cd ..

# Attendre que le backend soit prêt
echo -n "   Attente du backend"
for i in {1..15}; do
    if curl -s http://localhost:8000 > /dev/null 2>&1; then
        echo ""
        success "Backend démarré sur http://localhost:8000"
        break
    fi
    echo -n "."
    sleep 1
done

# Vérifier que le backend est démarré
if ! curl -s http://localhost:8000 > /dev/null 2>&1; then
    echo ""
    error "Le backend n'a pas démarré correctement"
    echo "   Vérifiez les logs: /tmp/rag-backend.log"
    kill $BACKEND_PID 2>/dev/null
    exit 1
fi

echo ""
echo "════════════════════════════════════════════════════════════"
step "Ouverture du frontend..."
echo "════════════════════════════════════════════════════════════"

# Ouvrir le frontend
if command -v xdg-open &> /dev/null; then
    xdg-open frontend/index.html > /dev/null 2>&1
elif command -v open &> /dev/null; then
    open frontend/index.html
else
    warning "Impossible d'ouvrir automatiquement le navigateur"
    echo "   Ouvrez manuellement: frontend/index.html"
fi

echo ""
echo "════════════════════════════════════════════════════════════"
echo -e "${GREEN}✅ Application démarrée avec succès!${NC}"
echo "════════════════════════════════════════════════════════════"
echo ""
echo "📊 URLs importantes:"
echo "   • Chat:        file://$(pwd)/frontend/index.html"
echo "   • Back-office: file://$(pwd)/frontend/admin.html"
echo "   • API:         http://localhost:8000"
echo "   • Ollama:      http://localhost:11434"
echo ""
echo "📝 Logs:"
echo "   • Backend: /tmp/rag-backend.log"
echo "   • Ollama:  /tmp/ollama.log"
echo ""
echo "🛑 Pour arrêter:"
echo "   • Appuyez sur Ctrl+C dans ce terminal"
echo "   • Ou: kill $BACKEND_PID"
echo ""
echo "🚀 Premiers pas:"
echo "   1. Cliquez sur 'Charger données d'exemple'"
echo "   2. Posez une question: 'Qui est le CEO de TechInnovate?'"
echo "   3. Explorez le back-office (⚙️)"
echo ""
echo "📖 Documentation:"
echo "   • INSTALL.md - Guide d'installation"
echo "   • QUICKSTART.md - Démarrage rapide"
echo "   • BACKOFFICE_GUIDE.md - Guide du back-office"
echo ""
echo "════════════════════════════════════════════════════════════"

# Garder le script actif et écouter Ctrl+C
cleanup() {
    echo ""
    echo "🛑 Arrêt de l'application..."
    kill $BACKEND_PID 2>/dev/null
    # Ollama continue de tourner pour d'autres utilisations
    echo "✅ Backend arrêté"
    echo "💡 Ollama continue de fonctionner en arrière-plan"
    exit 0
}

trap cleanup SIGINT SIGTERM

echo "💡 Appuyez sur Ctrl+C pour arrêter l'application"
echo ""

# Attendre le signal
wait $BACKEND_PID
