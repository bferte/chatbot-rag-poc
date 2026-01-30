# 🤖 Chatbot RAG - Proof of Concept

Un système de chatbot intelligent avec **Retrieval-Augmented Generation (RAG)** 100% open source.

## 🎯 Fonctionnalités

- ✅ Upload de documents (PDF, DOCX, TXT, HTML)
- ✅ **Détection intelligente de contenu** 🧠
  - **Analyse automatique** pour choisir entre OCR et Vision
  - **Tesseract OCR** pour documents textuels
  - **LLaVA Vision** pour images complexes
  - **Mode Hybride** pour contenu mixte
- ✅ Extraction de texte depuis des images (OCR)
- ✅ Ajout manuel de texte
- ✅ Recherche sémantique dans la base de connaissances
- ✅ Réponses générées par LLM local (Ollama)
- ✅ Interface web moderne et responsive
- ✅ 100% Open Source - Aucun coût d'API

## 🛠️ Technologies Utilisées

### Backend
- **FastAPI** - Framework web Python
- **ChromaDB** - Base de données vectorielle
- **Ollama** - LLM local (Llama 3.2, Mistral, etc.)
- **Sentence Transformers** - Génération d'embeddings
- **LangChain** - Orchestration RAG

### Traitement de documents
- **PyPDF2** - Extraction texte PDF
- **python-docx** - Extraction texte Word
- **BeautifulSoup** - Parsing HTML
- **Tesseract OCR** - Extraction texte images

### Frontend
- HTML5, CSS3, JavaScript vanilla
- Interface moderne et responsive

## 🚀 Installation et Démarrage

### 🎯 Démarrage Rapide (5 minutes)

**1. Prérequis:**
- Python 3.9+
- Ollama

**2. Installation:**
```bash
cd chatbot-rag-poc
cd backend && pip install -r requirements.txt
ollama pull llama3.2
```

**3. Lancement:**
```bash
# Linux/Mac
./start.sh

# Windows
start.bat
```

**📖 Guide complet:** Consultez **[INSTALL.md](INSTALL.md)** pour des instructions détaillées et le dépannage.

---

## 📋 Prérequis

### 1. Python 3.9+
```bash
python --version
```

### 2. Ollama
Téléchargez et installez Ollama depuis: https://ollama.ai

### 3. Tesseract OCR (optionnel, pour les images)
**Linux (Ubuntu/Debian):**
```bash
sudo apt-get install tesseract-ocr tesseract-ocr-fra
```

**MacOS:**
```bash
brew install tesseract tesseract-lang
```

**Windows:**
Téléchargez depuis: https://github.com/UB-Mannheim/tesseract/wiki

## 🚀 Installation

### Étape 1: Cloner le projet
```bash
git clone <votre-repo>
cd chatbot-rag-poc
```

### Étape 2: Installer les dépendances Python
```bash
cd backend
pip install -r requirements.txt
```

Si vous êtes sur Linux/Mac, créez un environnement virtuel:
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# ou
venv\Scripts\activate  # Windows
pip install -r requirements.txt
```

### Étape 3: Télécharger les modèles Ollama

**Modèle LLM (requis):**
```bash
# Llama 3.2 (recommandé - 2GB)
ollama pull llama3.2

# OU Mistral (alternative - 4GB)
ollama pull mistral

# OU Llama 3 (plus puissant - 4.7GB)
ollama pull llama3
```

**Modèle Vision (optionnel mais recommandé pour images complexes):**
```bash
# LLaVA pour l'analyse d'images avancée
ollama pull llava

# Ou version plus légère
ollama pull llava:7b
```

**Note:** Le modèle par défaut dans `rag_engine.py` est `llama3.2`. Pour changer:
- Ouvrez `backend/rag_engine.py`
- Ligne 24: `self.model = "llama3.2"` → changez en `"mistral"` ou `"llama3"`

**💡 LLaVA (optionnel):** Si vous ne l'installez pas, le système utilisera uniquement Tesseract OCR pour les images. Pour activer la détection intelligente avec analyse visuelle avancée, installez LLaVA.

## 🎮 Lancement

### 1. Démarrer Ollama
Dans un terminal:
```bash
ollama serve
```

Laissez ce terminal ouvert.

### 2. Démarrer le backend
Dans un nouveau terminal:
```bash
cd backend
python app.py
```

Le backend sera accessible sur: http://localhost:8000

### 3. Ouvrir le frontend
Ouvrez simplement le fichier `frontend/index.html` dans votre navigateur:
```bash
# Linux
xdg-open frontend/index.html

# MacOS
open frontend/index.html

# Windows
start frontend/index.html
```

Ou utilisez un serveur HTTP simple:
```bash
cd frontend
python -m http.server 3000
# Puis ouvrir: http://localhost:3000
```

## 📖 Utilisation

### 1. Ajouter des documents

**Option A: Upload de fichiers**
- Cliquez sur "📁 Uploader"
- Sélectionnez un fichier (PDF, DOCX, TXT, HTML, image)
- Le système analysera automatiquement le contenu et choisira la meilleure méthode d'extraction

**🧠 Détection intelligente:**
- **Documents textuels** (factures, lettres) → Tesseract OCR
- **Images complexes** (photos, infographies) → LLaVA Vision
- **Contenu mixte** (graphiques annotés) → Mode Hybride

**Option B: Texte manuel**
- Collez votre texte dans la zone de texte
- Cliquez sur "➕ Ajouter"

**Option C: Charger l'exemple**
- Cliquez sur "Charger données d'exemple"
- Un dataset d'exemple sera ajouté

### 2. Poser des questions

Tapez votre question dans le chat et appuyez sur Entrée.

**Exemples de questions (avec les données d'exemple):**
- "Qui est le CEO de TechInnovate?"
- "Quels sont les services proposés?"
- "Quels sont les horaires d'ouverture?"
- "Comment contacter l'entreprise?"

### 3. Gérer la base de connaissances

- **Statistiques:** Voir le nombre de documents indexés
- **Réinitialiser:** Supprimer tous les documents de la base

## 🏗️ Architecture

```
┌─────────────────┐
│   Frontend      │
│  (HTML/CSS/JS)  │
└────────┬────────┘
         │ HTTP
         ▼
┌─────────────────┐
│   FastAPI       │
│   Backend       │
└────────┬────────┘
         │
    ┌────┴────┐
    ▼         ▼
┌─────────┐ ┌──────────┐
│ ChromaDB│ │  Ollama  │
│ Vector  │ │   LLM    │
│   DB    │ │          │
└─────────┘ └──────────┘
```

## 🔧 Configuration

### Changer le modèle LLM
Éditez `backend/rag_engine.py`, ligne 24:
```python
self.model = "llama3.2"  # Changez en "mistral", "llama3", etc.
```

### Ajuster la taille des chunks
Éditez `backend/rag_engine.py`, ligne 36:
```python
def _chunk_text(self, text: str, chunk_size: int = 500, overlap: int = 50):
```

### Changer le nombre de résultats de recherche
Éditez `backend/rag_engine.py`, ligne 76:
```python
def query(self, question: str, n_results: int = 3):
```

## 📊 API Endpoints

### POST /chat
Poser une question
```json
{
  "question": "Qui est le CEO?"
}
```

### POST /ingest/file
Uploader un fichier
```
Content-Type: multipart/form-data
file: <fichier>
```

### POST /ingest/text
Ajouter du texte
```
?content=<texte>&source=<nom_source>
```

### GET /stats
Obtenir les statistiques

### DELETE /reset
Réinitialiser la base de données

## 🐛 Dépannage

### Erreur: "Impossible de se connecter à Ollama"
- Vérifiez qu'Ollama est démarré: `ollama serve`
- Vérifiez que le port 11434 est libre

### Erreur: "Module not found"
- Assurez-vous d'avoir installé toutes les dépendances: `pip install -r requirements.txt`

### Erreur OCR (images)
- Installez Tesseract OCR
- Vérifiez l'installation: `tesseract --version`

### Le frontend ne se connecte pas au backend
- Vérifiez que le backend est sur le port 8000
- Désactivez les bloqueurs de pop-up/CORS dans votre navigateur

### ChromaDB: Erreur de permissions
```bash
sudo chown -R $USER:$USER ./backend/chroma_db
```

## 🚀 Prochaines étapes

### 🧠 Détection Intelligente
Consultez **[INTELLIGENT_DETECTION.md](INTELLIGENT_DETECTION.md)** pour :
- Comment fonctionne la détection automatique
- Installation et configuration de LLaVA
- Personnalisation des seuils de décision
- Cas d'usage et exemples
- Tests et debug

### Pour intégrer à votre site Drupal:
1. Créez un module Drupal custom
2. Ajoutez l'interface du chatbot via un block
3. Créez une API Drupal qui communique avec le backend RAG
4. Ajoutez un cron pour indexer automatiquement les nouveaux contenus

## 📝 Licence

MIT License - Libre d'utilisation

## 🤝 Contribution

Les contributions sont les bienvenues ! N'hésitez pas à ouvrir une issue ou une pull request.

## 📧 Support

Pour toute question, ouvrez une issue sur GitHub.

---

**Note:** Ce POC est conçu pour être simple et éducatif. Pour une utilisation en production, considérez:
- Authentification et sécurité
- Rate limiting
- Gestion d'erreurs plus robuste
- Tests unitaires
- Monitoring et logs
- Déploiement avec Docker
