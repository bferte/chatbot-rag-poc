# 🚀 Guide d'Installation - Chatbot RAG

## 📋 Table des matières

1. [Prérequis](#prérequis)
2. [Installation](#installation)
3. [Configuration](#configuration)
4. [Démarrage](#démarrage)
5. [Vérification](#vérification)
6. [Premiers pas](#premiers-pas)
7. [Dépannage](#dépannage)

---

## 📦 Prérequis

### 1. Python 3.9 ou supérieur

**Vérifier l'installation :**
```bash
python --version
# ou
python3 --version
```

**Si non installé :**
- **Windows** : https://www.python.org/downloads/
- **macOS** : `brew install python3`
- **Linux (Ubuntu/Debian)** : `sudo apt-get install python3 python3-pip`

### 2. Ollama

**Installation :**

**Windows :**
1. Téléchargez depuis https://ollama.ai
2. Exécutez l'installateur
3. Ollama démarre automatiquement

**macOS :**
```bash
# Télécharger depuis https://ollama.ai
# ou via Homebrew
brew install ollama
```

**Linux :**
```bash
curl https://ollama.ai/install.sh | sh
```

**Vérifier l'installation :**
```bash
ollama --version
```

### 3. Tesseract OCR (optionnel mais recommandé)

**Pour l'extraction de texte depuis les images**

**Windows :**
1. Téléchargez depuis : https://github.com/UB-Mannheim/tesseract/wiki
2. Installez et notez le chemin d'installation
3. Ajoutez au PATH si nécessaire

**macOS :**
```bash
brew install tesseract tesseract-lang
```

**Linux (Ubuntu/Debian) :**
```bash
sudo apt-get install tesseract-ocr tesseract-ocr-fra tesseract-ocr-eng
```

**Vérifier :**
```bash
tesseract --version
```

### 4. Poppler (optionnel - pour PDFs en images)

**macOS :**
```bash
brew install poppler
```

**Linux (Ubuntu/Debian) :**
```bash
sudo apt-get install poppler-utils
```

**Windows :**
- Téléchargez depuis : https://github.com/oschwartz10612/poppler-windows/releases
- Extrayez et ajoutez au PATH

---

## 📥 Installation

### Étape 1 : Télécharger le projet

**Option A : Décompresser le ZIP**
```bash
# Extraire l'archive téléchargée
unzip chatbot-rag-poc.zip
cd chatbot-rag-poc
```

**Option B : Cloner depuis Git (si disponible)**
```bash
git clone <url-du-repo>
cd chatbot-rag-poc
```

### Étape 2 : Installer les dépendances Python

**Linux/macOS :**
```bash
# Créer un environnement virtuel (recommandé)
cd backend
python3 -m venv venv

# Activer l'environnement virtuel
source venv/bin/activate

# Installer les dépendances
pip install -r requirements.txt
```

**Windows :**
```bash
# Créer un environnement virtuel (recommandé)
cd backend
python -m venv venv

# Activer l'environnement virtuel
venv\Scripts\activate

# Installer les dépendances
pip install -r requirements.txt
```

**Installation sans environnement virtuel :**
```bash
cd backend
pip install -r requirements.txt --break-system-packages
```

### Étape 3 : Télécharger les modèles Ollama

**Modèle LLM (requis) :**
```bash
# Llama 3.2 - Recommandé pour débuter (2GB)
ollama pull llama3.2
```

**Autres options :**
```bash
# Mistral (4GB) - Plus puissant
ollama pull mistral

# Llama 3 (4.7GB) - Meilleure qualité
ollama pull llama3
```

**Modèle Vision (optionnel mais recommandé) :**
```bash
# LLaVA pour analyse d'images avancée
ollama pull llava

# ou version plus légère
ollama pull llava:7b
```

**Vérifier les modèles installés :**
```bash
ollama list
```

---

## ⚙️ Configuration

### Configuration automatique

Le système utilise des valeurs par défaut optimales. Aucune configuration manuelle n'est nécessaire pour commencer !

### Configuration manuelle (optionnel)

Si vous voulez personnaliser avant le premier démarrage, éditez :

**`backend/rag_engine.py` (ligne 24)** - Changer le modèle :
```python
self.model = "llama3.2"  # Changez en "mistral" ou "llama3" si besoin
```

Toutes les autres configurations peuvent être faites via le back-office une fois le système démarré.

---

## 🚀 Démarrage

### Méthode 1 : Script automatique (Recommandé)

**Linux/macOS :**
```bash
chmod +x start.sh
./start.sh
```

**Windows :**
```bash
start.bat
```

Le script va :
1. ✅ Vérifier que tout est installé
2. ✅ Démarrer Ollama si nécessaire
3. ✅ Lancer le backend
4. ✅ Ouvrir le frontend dans votre navigateur

### Méthode 2 : Démarrage manuel

**Terminal 1 - Ollama :**
```bash
ollama serve
```
*Laissez ce terminal ouvert*

**Terminal 2 - Backend :**
```bash
cd backend
source venv/bin/activate  # Linux/Mac
# ou venv\Scripts\activate  # Windows

python app.py
```
*Le backend démarre sur http://localhost:8000*

**Terminal 3 - Frontend (optionnel) :**

**Option A : Ouvrir directement**
```bash
# Linux
xdg-open frontend/index.html

# macOS
open frontend/index.html

# Windows
start frontend/index.html
```

**Option B : Serveur HTTP**
```bash
cd frontend
python -m http.server 3000
# Puis ouvrir http://localhost:3000
```

---

## ✅ Vérification

### 1. Vérifier Ollama
```bash
curl http://localhost:11434/api/tags
```
Devrait retourner la liste des modèles installés.

### 2. Vérifier le Backend
```bash
curl http://localhost:8000
```
Devrait retourner : `{"message":"RAG Chatbot API is running"}`

### 3. Vérifier le Frontend

Ouvrez `frontend/index.html` dans votre navigateur.

Vous devriez voir :
- ✅ Interface du chatbot
- ✅ Section "Base de Connaissances"
- ✅ Message de bienvenue

### 4. Test complet

1. **Charger des données d'exemple :**
   - Cliquez sur "Charger données d'exemple"
   - Attendez le message de confirmation

2. **Poser une question :**
   - Tapez : "Qui est le CEO de TechInnovate?"
   - Cliquez Entrée ou sur ➤

3. **Vérifier la réponse :**
   - Vous devriez voir une réponse avec le nom du CEO
   - KPIs affichés (temps, confiance, tokens, sources)

---

## 🎯 Premiers Pas

### 1. Ajouter vos propres documents

**Via l'interface :**
1. Cliquez sur "📁 Uploader"
2. Sélectionnez un fichier (PDF, DOCX, TXT, HTML, image)
3. Le système analyse et indexe automatiquement

**Formats supportés :**
- 📄 PDF
- 📝 Word (DOCX)
- 📄 Texte (TXT)
- 🌐 HTML
- 🖼️ Images (PNG, JPG, JPEG, GIF, BMP, TIFF)

### 2. Poser des questions

Tapez simplement vos questions dans le chat. Le système :
- 🔍 Recherche dans vos documents
- 🧠 Génère une réponse contextuelle
- 📊 Affiche les KPIs de performance
- 📚 Cite les sources utilisées

### 3. Accéder au Back-Office

**Cliquez sur ⚙️** en haut à droite du chat ou ouvrez `admin.html`.

Dans le back-office, vous pouvez :
- ⚙️ Ajuster tous les paramètres
- 📊 Voir les statistiques
- 📝 Consulter l'historique
- 🎯 Optimiser les performances

### 4. Optimiser la configuration

Consultez `BACKOFFICE_GUIDE.md` pour apprendre à :
- Améliorer la vitesse
- Augmenter la précision
- Adapter selon votre cas d'usage

---

## 🐛 Dépannage

### Problème : "Ollama not responding"

**Cause :** Ollama n'est pas démarré

**Solution :**
```bash
ollama serve
```

**Vérifier :**
```bash
curl http://localhost:11434/api/tags
```

### Problème : "Model not found"

**Cause :** Le modèle n'est pas téléchargé

**Solution :**
```bash
ollama pull llama3.2
```

**Vérifier :**
```bash
ollama list
```

### Problème : "Address already in use" (port 8000)

**Cause :** Le port est déjà utilisé

**Solution :**

**Trouver le processus :**
```bash
# Linux/Mac
lsof -i :8000

# Windows
netstat -ano | findstr :8000
```

**Tuer le processus :**
```bash
# Linux/Mac
kill -9 <PID>

# Windows
taskkill /PID <PID> /F
```

**Ou changer le port dans `backend/app.py` :**
```python
# Ligne dernière
uvicorn.run(app, host="0.0.0.0", port=8001)  # Changez en 8001
```

Et dans `frontend/app.js` :
```javascript
// Ligne 2
const API_BASE_URL = 'http://localhost:8001';
```

### Problème : "ModuleNotFoundError"

**Cause :** Dépendances non installées

**Solution :**
```bash
cd backend
source venv/bin/activate  # ou venv\Scripts\activate sur Windows
pip install -r requirements.txt
```

### Problème : Erreur Tesseract

**Cause :** Tesseract non installé ou non dans le PATH

**Solution :**
- Vérifier installation : `tesseract --version`
- Réinstaller si nécessaire (voir section Prérequis)
- **Windows :** Ajouter au PATH

**Workaround temporaire :** Le système fonctionne sans Tesseract, mais sans OCR pour images.

### Problème : "Connection refused" dans le frontend

**Cause :** Backend pas démarré ou mauvaise URL

**Vérifier :**
1. Backend démarré : `curl http://localhost:8000`
2. URL correcte dans `frontend/app.js`

**Solution :**
- Démarrer le backend : `cd backend && python app.py`
- Vérifier CORS dans `backend/app.py`

### Problème : LLaVA ne fonctionne pas

**Cause :** Modèle non installé

**Solution :**
```bash
ollama pull llava
```

**Comportement :** Sans LLaVA, le système utilise uniquement Tesseract OCR (toujours fonctionnel).

### Problème : Réponses très lentes

**Causes possibles :**
- Modèle trop lourd pour votre machine
- Trop de résultats de recherche

**Solutions :**
1. **Utiliser modèle plus léger :**
   ```bash
   ollama pull llama3.2  # Au lieu de llama3
   ```

2. **Dans le back-office :**
   - Réduire "Nombre de résultats" (3 → 2)
   - Réduire "Tokens max" (1000 → 500)

3. **Vérifier ressources :**
   ```bash
   # RAM disponible
   free -h  # Linux
   top      # Mac/Linux
   ```

### Problème : Aucune réponse trouvée

**Cause :** Documents pas indexés ou question hors sujet

**Solutions :**
1. Vérifier documents indexés (stats dans sidebar)
2. Essayer question plus simple
3. Baisser seuil de similarité dans back-office

---

## 📚 Documentation Complète

- **README.md** - Vue d'ensemble
- **QUICKSTART.md** - Démarrage rapide
- **BACKOFFICE_GUIDE.md** - Guide du back-office
- **INTELLIGENT_DETECTION.md** - Détection intelligente
- **TROUBLESHOOTING.md** - Dépannage approfondi
- **DRUPAL_INTEGRATION.md** - Intégration Drupal

---

## 🎓 Tutoriel Vidéo (Script)

### Partie 1 : Installation (5 min)

```
1. Installer Python
2. Installer Ollama
3. Télécharger projet
4. pip install -r requirements.txt
5. ollama pull llama3.2
6. ./start.sh
```

### Partie 2 : Premier usage (5 min)

```
1. Charger données d'exemple
2. Poser une question
3. Observer les KPIs
4. Uploader un document
5. Re-poser une question
```

### Partie 3 : Configuration (5 min)

```
1. Ouvrir back-office
2. Ajuster paramètres
3. Voir impact sur KPIs
4. Optimiser pour votre cas
```

---

## ✅ Checklist d'installation

- [ ] Python 3.9+ installé
- [ ] Ollama installé
- [ ] Tesseract installé (optionnel)
- [ ] Dépendances Python installées
- [ ] Modèle Llama 3.2 téléchargé
- [ ] LLaVA téléchargé (optionnel)
- [ ] Backend démarre sans erreur
- [ ] Frontend s'affiche correctement
- [ ] Test avec données d'exemple réussi

---

## 🚀 Commandes Rapides

### Démarrage complet
```bash
# Terminal 1
ollama serve

# Terminal 2
cd backend && source venv/bin/activate && python app.py

# Terminal 3 (ou double-clic)
open frontend/index.html
```

### Arrêt
```bash
# Ctrl+C dans les terminaux backend et Ollama
```

### Mise à jour des modèles
```bash
ollama pull llama3.2
ollama pull llava
```

### Réinstallation dépendances
```bash
cd backend
pip install -r requirements.txt --upgrade
```

---

## 🎉 C'est prêt !

Votre chatbot RAG est maintenant opérationnel ! 

**Prochaines étapes :**
1. 📄 Ajoutez vos documents
2. 💬 Testez avec vos questions
3. ⚙️ Optimisez via le back-office
4. 🚀 Profitez !

**Besoin d'aide ?**
- Consultez `TROUBLESHOOTING.md`
- Vérifiez les logs du backend
- Testez avec configuration par défaut

**Bon chat ! 🤖✨**
