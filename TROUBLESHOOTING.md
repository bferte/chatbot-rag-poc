# 🔧 Guide de dépannage

Ce guide vous aide à résoudre les problèmes courants lors de l'utilisation du chatbot RAG.

## 📋 Table des matières

1. [Problèmes d'installation](#problèmes-dinstallation)
2. [Erreurs du backend](#erreurs-du-backend)
3. [Problèmes Ollama](#problèmes-ollama)
4. [Problèmes ChromaDB](#problèmes-chromadb)
5. [Erreurs du frontend](#erreurs-du-frontend)
6. [Problèmes de performance](#problèmes-de-performance)
7. [Problèmes de qualité des réponses](#problèmes-de-qualité-des-réponses)

---

## Problèmes d'installation

### ❌ "pip install failed" ou erreur d'installation Python

**Symptômes:**
```
ERROR: Could not build wheels for X
```

**Solutions:**

1. **Mettre à jour pip:**
```bash
pip install --upgrade pip
```

2. **Installer les dépendances système (Linux/Ubuntu):**
```bash
sudo apt-get update
sudo apt-get install python3-dev build-essential
```

3. **Installer les dépendances système (MacOS):**
```bash
brew install python@3.11
xcode-select --install
```

4. **Utiliser une version de Python compatible:**
```bash
python3.11 -m venv venv
```

### ❌ "ModuleNotFoundError" lors du lancement

**Symptômes:**
```
ModuleNotFoundError: No module named 'fastapi'
```

**Solutions:**

1. **Vérifier l'environnement virtuel:**
```bash
which python  # Doit pointer vers venv/bin/python
```

2. **Réinstaller les dépendances:**
```bash
source venv/bin/activate  # ou venv\Scripts\activate sur Windows
pip install -r requirements.txt
```

3. **Vérifier l'installation:**
```bash
pip list | grep fastapi
```

---

## Erreurs du backend

### ❌ "Address already in use" - Port 8000 occupé

**Symptômes:**
```
ERROR: [Errno 48] Address already in use
```

**Solutions:**

1. **Trouver le processus utilisant le port:**
```bash
# Linux/Mac
lsof -i :8000

# Windows
netstat -ano | findstr :8000
```

2. **Tuer le processus:**
```bash
# Linux/Mac
kill -9 <PID>

# Windows
taskkill /PID <PID> /F
```

3. **Changer le port dans app.py:**
```python
uvicorn.run(app, host="0.0.0.0", port=8001)  # Utiliser 8001 au lieu de 8000
```

### ❌ "Connection refused" lors des requêtes API

**Symptômes:**
```
ConnectionRefusedError: [Errno 61] Connection refused
```

**Solutions:**

1. **Vérifier que le backend est démarré:**
```bash
curl http://localhost:8000
```

2. **Vérifier les logs du backend:**
```bash
cd backend
python app.py
# Regarder les erreurs
```

3. **Vérifier le firewall:**
```bash
# Linux
sudo ufw allow 8000

# MacOS
# Système > Sécurité > Pare-feu
```

### ❌ "Validation error" lors de l'upload de fichiers

**Symptômes:**
```
422 Unprocessable Entity
```

**Solutions:**

1. **Vérifier le format du fichier:** Seuls PDF, DOCX, TXT, HTML et images sont supportés

2. **Vérifier la taille du fichier:** Maximum 5MB par défaut

3. **Ajouter des logs de debug dans `document_processor.py`:**
```python
def process_file(self, file_path: str) -> str:
    print(f"Processing file: {file_path}")
    _, ext = os.path.splitext(file_path.lower())
    print(f"Extension detected: {ext}")
    # ...
```

---

## Problèmes Ollama

### ❌ "Could not connect to Ollama"

**Symptômes:**
```
Impossible de se connecter à Ollama
```

**Solutions:**

1. **Vérifier qu'Ollama est installé:**
```bash
ollama --version
```

2. **Démarrer Ollama:**
```bash
ollama serve
```

3. **Vérifier qu'Ollama répond:**
```bash
curl http://localhost:11434/api/tags
```

4. **Tester avec une requête simple:**
```bash
ollama run llama3.2 "Hello"
```

### ❌ "Model not found"

**Symptômes:**
```
Error: model 'llama3.2' not found
```

**Solutions:**

1. **Lister les modèles installés:**
```bash
ollama list
```

2. **Télécharger le modèle:**
```bash
ollama pull llama3.2
```

3. **Vérifier l'espace disque:**
```bash
df -h  # Minimum 5GB libre
```

### ❌ Ollama est lent ou plante

**Symptômes:**
- Réponses très lentes (>60 secondes)
- Ollama qui crash
- Mémoire saturée

**Solutions:**

1. **Vérifier la RAM disponible:**
```bash
free -h  # Minimum 8GB recommandé
```

2. **Utiliser un modèle plus léger:**
```bash
ollama pull llama3.2  # 2GB au lieu de llama3 (4.7GB)
```

3. **Limiter le contexte dans `rag_engine.py`:**
```python
def _chunk_text(self, text: str, chunk_size: int = 300, overlap: int = 30):
```

4. **Redémarrer Ollama:**
```bash
pkill ollama
ollama serve
```

---

## Problèmes ChromaDB

### ❌ "Database locked" ou erreur de permissions

**Symptômes:**
```
sqlite3.OperationalError: database is locked
```

**Solutions:**

1. **Fermer tous les processus utilisant ChromaDB:**
```bash
pkill -f "python app.py"
```

2. **Vérifier les permissions:**
```bash
ls -la backend/chroma_db/
sudo chown -R $USER:$USER backend/chroma_db/
```

3. **Réinitialiser la base:**
```bash
rm -rf backend/chroma_db/
# Relancer le backend
```

### ❌ "Collection not found"

**Symptômes:**
```
ValueError: Collection not found
```

**Solutions:**

1. **La base a été supprimée/corrompue - réinitialiser:**
```bash
# Via l'interface web
curl -X DELETE http://localhost:8000/reset

# Ou manuellement
rm -rf backend/chroma_db/
```

2. **Réindexer les documents**

### ❌ ChromaDB prend trop d'espace disque

**Solutions:**

1. **Vérifier la taille:**
```bash
du -sh backend/chroma_db/
```

2. **Compacter la base (dans `rag_engine.py`):**
```python
def compact_database(self):
    self.chroma_client.reset()
    self.collection = self.chroma_client.create_collection("knowledge_base")
```

---

## Erreurs du frontend

### ❌ "CORS error" dans la console du navigateur

**Symptômes:**
```
Access to fetch at 'http://localhost:8000/chat' has been blocked by CORS policy
```

**Solutions:**

1. **Vérifier la configuration CORS dans `app.py`:**
```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Doit être présent
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

2. **Redémarrer le backend après modification**

3. **Désactiver temporairement CORS dans le navigateur (dev uniquement):**
```bash
# Chrome
open -na "Google Chrome" --args --disable-web-security --user-data-dir=/tmp/chrome_dev
```

### ❌ "Failed to fetch" dans le frontend

**Symptômes:**
```
TypeError: Failed to fetch
```

**Solutions:**

1. **Vérifier l'URL de l'API dans `app.js`:**
```javascript
const API_BASE_URL = 'http://localhost:8000';  // Doit correspondre au backend
```

2. **Ouvrir la console du navigateur (F12) pour plus de détails**

3. **Tester l'API manuellement:**
```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"question":"test"}'
```

### ❌ L'interface ne s'affiche pas correctement

**Solutions:**

1. **Vider le cache du navigateur:** Ctrl+Shift+R (ou Cmd+Shift+R sur Mac)

2. **Vérifier que tous les fichiers sont présents:**
```bash
ls frontend/
# Doit contenir: index.html, style.css, app.js
```

3. **Ouvrir la console du navigateur (F12)** pour voir les erreurs JavaScript

---

## Problèmes de performance

### ❌ Réponses très lentes (>30 secondes)

**Causes possibles:**
1. Modèle trop lourd pour votre machine
2. Trop de documents dans la base
3. Chunks trop gros

**Solutions:**

1. **Utiliser un modèle plus léger:**
```bash
ollama pull llama3.2  # Au lieu de llama3
```

2. **Réduire le nombre de résultats de recherche dans `rag_engine.py`:**
```python
def query(self, question: str, n_results: int = 2):  # Au lieu de 3
```

3. **Optimiser la taille des chunks:**
```python
def _chunk_text(self, text: str, chunk_size: int = 300, overlap: int = 30):
```

4. **Limiter le contexte envoyé à Ollama:**
```python
# Dans _generate_answer
context = "\n\n".join(relevant_docs[:2])  # Limiter à 2 docs
```

### ❌ Upload de fichiers lent

**Solutions:**

1. **Réduire la taille des fichiers avant upload**

2. **Augmenter le timeout dans `app.js`:**
```javascript
fetch(url, {
    // ...
    signal: AbortSignal.timeout(120000)  // 2 minutes
})
```

---

## Problèmes de qualité des réponses

### ❌ Le chatbot ne trouve pas les informations

**Causes:**
1. Documents mal indexés
2. Question mal formulée
3. Embeddings de mauvaise qualité

**Solutions:**

1. **Vérifier que les documents sont bien indexés:**
```bash
curl http://localhost:8000/stats
```

2. **Tester la recherche directement dans ChromaDB:**
```python
# Dans rag_engine.py, ajouter une fonction de debug
def debug_search(self, query: str):
    embedding = self._generate_embeddings([query])[0]
    results = self.collection.query(query_embeddings=[embedding], n_results=5)
    print("Results:", results)
    return results
```

3. **Reformuler la question de manière plus précise**

4. **Augmenter le nombre de résultats:**
```python
def query(self, question: str, n_results: int = 5):  # Au lieu de 3
```

### ❌ Les réponses sont incorrectes ou hors sujet

**Solutions:**

1. **Améliorer le prompt dans `rag_engine.py`:**
```python
prompt = f"""Tu es un assistant IA expert. Réponds UNIQUEMENT avec les informations du contexte fourni.
Si l'information n'est pas dans le contexte, dis clairement "Cette information n'est pas disponible dans ma base de connaissances."
Sois précis et concis.

Contexte:
{context}

Question: {question}

Réponse précise:"""
```

2. **Nettoyer les documents avant indexation:**
- Supprimer les menus, headers, footers
- Garder uniquement le contenu pertinent

3. **Utiliser un meilleur modèle:**
```bash
ollama pull mistral  # Plus précis que llama3.2
```

### ❌ Les sources citées ne sont pas pertinentes

**Solutions:**

1. **Améliorer les métadonnées lors de l'indexation:**
```python
metadatas = [{
    "source": source,
    "chunk_index": i,
    "title": "Titre du document",  # Ajouter plus de contexte
    "section": "Section X"
}]
```

2. **Filtrer les sources dupliquées dans la réponse**

---

## 🆘 Obtenir de l'aide

Si vous ne trouvez pas de solution:

1. **Activer les logs détaillés:**
```python
# Dans app.py
import logging
logging.basicConfig(level=logging.DEBUG)
```

2. **Vérifier les logs:**
```bash
tail -f rag_chatbot.log
```

3. **Créer un rapport de bug avec:**
   - Version de Python: `python --version`
   - Version d'Ollama: `ollama --version`
   - Système d'exploitation
   - Logs d'erreur complets
   - Étapes pour reproduire le problème

4. **Ressources utiles:**
   - Documentation Ollama: https://ollama.ai/docs
   - Documentation ChromaDB: https://docs.trychroma.com
   - Documentation FastAPI: https://fastapi.tiangolo.com
   - Documentation Sentence Transformers: https://www.sbert.net

---

## 🔍 Commandes de diagnostic

Script de diagnostic complet:

```bash
#!/bin/bash

echo "=== Diagnostic Chatbot RAG ==="
echo ""

echo "1. Python version:"
python --version

echo ""
echo "2. Ollama status:"
curl -s http://localhost:11434/api/tags | python -m json.tool || echo "Ollama not responding"

echo ""
echo "3. Ollama models:"
ollama list

echo ""
echo "4. Backend status:"
curl -s http://localhost:8000 || echo "Backend not responding"

echo ""
echo "5. ChromaDB size:"
du -sh backend/chroma_db/ 2>/dev/null || echo "ChromaDB directory not found"

echo ""
echo "6. Available memory:"
free -h

echo ""
echo "7. Disk space:"
df -h .

echo ""
echo "8. Python packages:"
pip list | grep -E "fastapi|chromadb|sentence|torch"
```

Sauvegardez ce script sous `diagnostic.sh` et exécutez-le:
```bash
chmod +x diagnostic.sh
./diagnostic.sh
```
