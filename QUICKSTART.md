# 📚 Guide de référence rapide

## 🚀 Démarrage rapide (5 minutes)

### 1. Installation minimale
```bash
# 1. Installer Ollama
curl https://ollama.ai/install.sh | sh  # Linux/Mac
# Ou télécharger depuis https://ollama.ai pour Windows

# 2. Démarrer Ollama
ollama serve

# 3. Télécharger un modèle (dans un nouveau terminal)
ollama pull llama3.2

# 4. Installer les dépendances Python
cd backend
pip install -r requirements.txt

# 5. Lancer le backend
python app.py

# 6. Ouvrir le frontend
# Ouvrir frontend/index.html dans votre navigateur
```

### Ou utilisez le script automatique :
```bash
# Linux/Mac
./start.sh

# Windows
start.bat
```

---

## 📖 Commandes essentielles

### Backend
```bash
cd backend
source venv/bin/activate  # Linux/Mac
# ou venv\Scripts\activate sur Windows
python app.py
```

### Ollama
```bash
ollama serve              # Démarrer le serveur
ollama list               # Lister les modèles
ollama pull llama3.2      # Télécharger un modèle
ollama run llama3.2 "Hi"  # Tester un modèle
```

### API (avec curl)
```bash
# Tester la connexion
curl http://localhost:8000

# Poser une question
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"question":"Test"}'

# Obtenir les stats
curl http://localhost:8000/stats

# Réinitialiser la base
curl -X DELETE http://localhost:8000/reset
```

---

## 🎯 Flux de travail typique

### 1. Ajouter des connaissances
- **Via l'interface web :** Utilisez les boutons Upload ou Ajouter texte
- **Via l'API :**
```bash
# Texte
curl -X POST "http://localhost:8000/ingest/text?content=VotreTexte&source=test"

# Fichier
curl -X POST http://localhost:8000/ingest/file \
  -F "file=@document.pdf"
```

### 2. Interroger le chatbot
- **Via l'interface web :** Tapez votre question dans le chat
- **Via l'API :**
```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"question":"Votre question ici"}'
```

### 3. Gérer la base
```bash
# Voir les stats
curl http://localhost:8000/stats

# Réinitialiser (supprime tout)
curl -X DELETE http://localhost:8000/reset
```

---

## 🔧 Configurations importantes

### Changer le modèle LLM
**Fichier :** `backend/rag_engine.py` ligne 24
```python
self.model = "llama3.2"  # Options: llama3.2, mistral, llama3
```

### Ajuster la qualité vs vitesse
**Fichier :** `backend/rag_engine.py`
```python
# Ligne 36 - Taille des chunks (plus petit = plus rapide)
def _chunk_text(self, text: str, chunk_size: int = 500, overlap: int = 50):

# Ligne 76 - Nombre de résultats (moins = plus rapide)
def query(self, question: str, n_results: int = 3):
```

### Changer le port du backend
**Fichier :** `backend/app.py` dernière ligne
```python
uvicorn.run(app, host="0.0.0.0", port=8000)  # Changer 8000
```

**N'oubliez pas de mettre à jour dans le frontend :** `frontend/app.js` ligne 2
```javascript
const API_BASE_URL = 'http://localhost:8000';
```

---

## 📊 Modèles Ollama recommandés

| Modèle | Taille | Qualité | Vitesse | Usage |
|--------|--------|---------|---------|-------|
| llama3.2 | 2GB | ⭐⭐⭐ | ⚡⚡⚡ | **Recommandé pour débuter** |
| mistral | 4GB | ⭐⭐⭐⭐ | ⚡⚡ | Meilleur équilibre qualité/vitesse |
| llama3 | 4.7GB | ⭐⭐⭐⭐⭐ | ⚡ | Meilleure qualité mais lent |
| phi3 | 2.3GB | ⭐⭐⭐ | ⚡⚡⚡ | Alternatif léger |

### Installation :
```bash
ollama pull llama3.2   # Recommandé
ollama pull mistral    # Alternative
ollama pull llama3     # Si assez de RAM
```

---

## 🎨 Structure du projet

```
chatbot-rag-poc/
├── backend/                    # API Python
│   ├── app.py                 # Point d'entrée FastAPI
│   ├── rag_engine.py          # Logique RAG principale
│   ├── document_processor.py  # Traitement des fichiers
│   ├── requirements.txt       # Dépendances Python
│   └── chroma_db/            # Base vectorielle (créé automatiquement)
├── frontend/                  # Interface web
│   ├── index.html            # Page principale
│   ├── style.css             # Styles
│   └── app.js                # Logique JavaScript
├── README.md                  # Documentation principale
├── EXAMPLES.md               # Exemples de données
├── TROUBLESHOOTING.md        # Guide de dépannage
├── DRUPAL_INTEGRATION.md     # Guide Drupal
├── start.sh                  # Script de démarrage Linux/Mac
└── start.bat                 # Script de démarrage Windows
```

---

## 🔍 Points d'attention courants

### ✅ Avant de démarrer
- [ ] Python 3.9+ installé
- [ ] Ollama installé et démarré
- [ ] Au moins 8GB de RAM disponible
- [ ] 5GB d'espace disque libre
- [ ] Port 8000 et 11434 disponibles

### ✅ Après le démarrage
- [ ] Backend répond sur http://localhost:8000
- [ ] Ollama répond sur http://localhost:11434
- [ ] Frontend s'ouvre sans erreur console
- [ ] Stats affichent "0 documents" au départ

### ❌ Problèmes fréquents
1. **"Connection refused"** → Backend pas démarré
2. **"Ollama not responding"** → Ollama pas démarré (`ollama serve`)
3. **"Model not found"** → Télécharger le modèle (`ollama pull llama3.2`)
4. **Réponses lentes** → Utiliser un modèle plus léger
5. **"CORS error"** → Vérifier la config CORS dans app.py

---

## 📚 Documentation complète

- **README.md** - Guide d'installation détaillé
- **EXAMPLES.md** - Données de test et cas d'usage
- **TROUBLESHOOTING.md** - Solutions aux problèmes courants
- **DRUPAL_INTEGRATION.md** - Intégration avec Drupal

---

## 🎓 Exemples de questions

Après avoir chargé les données d'exemple :

**Questions simples :**
- "Qui est le CEO de TechInnovate?"
- "Quels sont les horaires d'ouverture?"
- "Comment vous contacter?"

**Questions complexes :**
- "Quelle est la politique de télétravail et combien de jours puis-je prendre?"
- "Compare les avantages de l'entreprise avec les congés disponibles"
- "Résume tous les moyens de contacter l'entreprise"

**Questions pour tester les limites :**
- "Quel est le salaire moyen?" (pas dans les données)
- "Combien d'employés?" (pas dans les données)
- "Quelle est la capitale de la France?" (hors contexte)

---

## 🚀 Prochaines étapes

### Pour améliorer le POC :
1. **Ajouter des fichiers réels** de votre domaine
2. **Tester différents modèles** pour trouver le meilleur compromis
3. **Ajuster les paramètres** (chunk size, n_results)
4. **Créer un dataset de test** avec questions/réponses attendues

### Pour passer en production :
1. **Sécurité** : Ajouter authentification et rate limiting
2. **Performance** : Caching, file d'attente
3. **Monitoring** : Logs, métriques, alertes
4. **Scalabilité** : Docker, Kubernetes
5. **Intégration Drupal** : Suivre DRUPAL_INTEGRATION.md

---

## 📞 Support

- Issues GitHub : Pour signaler des bugs
- Email : Pour questions spécifiques
- Documentation : Lire les fichiers .md fournis

---

**Bon développement ! 🎉**
