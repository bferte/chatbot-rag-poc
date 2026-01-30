# 🔍 Guide de Débogage Rapide

## Erreur 500 lors de l'upload d'image

### Diagnostic

Quand vous uploadez une image et obtenez une erreur 500, suivez ces étapes :

#### 1. Vérifier les logs du backend

Les logs s'affichent dans le terminal où vous avez lancé `python app.py`.

Recherchez les lignes avec `❌` ou `ERROR`.

#### 2. Erreurs courantes

### ❌ "TesseractNotFoundError"

**Erreur complète :**
```
pytesseract.pytesseract.TesseractNotFoundError: tesseract is not installed
```

**Cause :** Tesseract OCR n'est pas installé.

**Solution :**

**Ubuntu/Debian :**
```bash
sudo apt-get update
sudo apt-get install tesseract-ocr tesseract-ocr-fra tesseract-ocr-eng
```

**macOS :**
```bash
brew install tesseract tesseract-lang
```

**Windows :**
1. Téléchargez depuis: https://github.com/UB-Mannheim/tesseract/wiki
2. Installez (notez le chemin d'installation)
3. Ajoutez au PATH système :
   - Panneau de configuration → Système → Variables d'environnement
   - Ajoutez `C:\Program Files\Tesseract-OCR` au PATH
4. Redémarrez le terminal/backend

**Vérifier l'installation :**
```bash
tesseract --version
```

**Redémarrer le backend :**
```bash
cd backend
source venv/bin/activate  # Linux/Mac
# ou venv\Scripts\activate  # Windows
python app.py
```

---

### ❌ "No module named 'PIL'"

**Cause :** Pillow n'est pas installé.

**Solution :**
```bash
cd backend
source venv/bin/activate
pip install Pillow
```

---

### ❌ "Image file is truncated" ou "cannot identify image file"

**Cause :** Image corrompue ou format non supporté.

**Solution :**
1. Vérifiez que le fichier s'ouvre dans une visionneuse d'images
2. Essayez de reconvertir l'image :
   ```bash
   # Avec ImageMagick
   convert image.jpg image_fixed.jpg
   ```
3. Formats supportés : PNG, JPG, JPEG, GIF, BMP, TIFF

---

### ❌ "Tesseract failed to extract text"

**Cause :** Image de mauvaise qualité ou sans texte.

**Solutions :**

1. **Améliorer la qualité de l'image :**
   - Augmenter la résolution (minimum 300 DPI)
   - Améliorer le contraste
   - Éviter les images floues

2. **Tester avec une image simple :**
   - Créez une image de test avec du texte clair
   - Utilisez un screenshot de texte noir sur fond blanc

3. **Vérifier les langues installées :**
   ```bash
   tesseract --list-langs
   ```
   
   Devrait afficher au minimum : `fra`, `eng`

---

### ❌ "Connection to Ollama failed"

**Cause :** Ollama n'est pas démarré ou LLaVA non installé (si méthode Vision choisie).

**Solution :**

1. **Vérifier qu'Ollama tourne :**
   ```bash
   curl http://localhost:11434/api/tags
   ```

2. **Démarrer Ollama si nécessaire :**
   ```bash
   ollama serve
   ```

3. **Pour les images complexes, installer LLaVA :**
   ```bash
   ollama pull llava
   ```

**Sans LLaVA :** Le système utilisera automatiquement Tesseract OCR.

---

### ❌ "numpy not found" ou autre dépendance manquante

**Cause :** Dépendances non installées complètement.

**Solution :**
```bash
cd backend
source venv/bin/activate
pip install -r requirements.txt --upgrade
```

---

## 🧪 Tests de diagnostic

### Test 1 : Vérifier Tesseract

```bash
# Créer une image de test
echo "Hello World" | convert -pointsize 72 label:@- test.png

# Tester Tesseract
tesseract test.png stdout
```

Devrait afficher : `Hello World`

### Test 2 : Vérifier PIL/Pillow

```python
from PIL import Image
img = Image.open('test.png')
print(f"Mode: {img.mode}, Size: {img.size}")
```

### Test 3 : Vérifier l'upload via API

```bash
curl -X POST http://localhost:8000/ingest/file \
  -F "file=@test.png" \
  -v
```

### Test 4 : Vérifier les permissions

```bash
# Le dossier /tmp doit être accessible en écriture
touch /tmp/test.txt && rm /tmp/test.txt && echo "✅ /tmp accessible"
```

---

## 📋 Checklist de dépannage

Quand vous avez une erreur 500 sur upload d'image :

- [ ] Tesseract est installé : `tesseract --version`
- [ ] Les langues sont installées : `tesseract --list-langs`
- [ ] PIL/Pillow est installé : `pip list | grep Pillow`
- [ ] Numpy est installé : `pip list | grep numpy`
- [ ] Le fichier est une vraie image (ouvre dans visionneuse)
- [ ] Le format est supporté (PNG, JPG, etc.)
- [ ] /tmp est accessible en écriture
- [ ] Backend redémarré après installation Tesseract
- [ ] Logs backend consultés pour détails

---

## 🔧 Commandes de réparation rapide

**Réinstaller toutes les dépendances :**
```bash
cd backend
source venv/bin/activate
pip install --force-reinstall -r requirements.txt
```

**Réinitialiser l'environnement virtuel :**
```bash
cd backend
rm -rf venv
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

**Vérifier toutes les dépendances critiques :**
```bash
cd backend
source venv/bin/activate
python -c "
import PIL
import pytesseract
import numpy
import cv2
print('✅ Toutes les dépendances sont OK')
"
```

---

## 📞 Obtenir plus d'informations

### Activer les logs détaillés

Dans `backend/app.py`, ajoutez au début :
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

### Capturer les logs dans un fichier

```bash
cd backend
python app.py 2>&1 | tee backend.log
```

Les logs seront affichés ET sauvegardés dans `backend.log`.

### Tester en mode debug

```python
# backend/app.py
if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="debug")
```

---

## 🆘 Si rien ne fonctionne

### Solution de contournement temporaire

Si Tesseract ne peut pas être installé, vous pouvez :

1. **Utiliser uniquement LLaVA (sans OCR) :**
   - Installer LLaVA : `ollama pull llava`
   - Dans le back-office, désactiver la détection intelligente
   - Ou forcer la méthode Vision

2. **Convertir manuellement les images en texte :**
   - Utilisez un service OCR en ligne
   - Copiez le texte extrait
   - Ajoutez-le via "Ajouter du texte" dans l'interface

3. **Utiliser uniquement des documents texte :**
   - PDF textuels (non scannés)
   - DOCX, TXT, HTML
   - Éviter les images pour l'instant

---

## 📨 Rapporter un bug

Si l'erreur persiste, collectez ces informations :

```bash
# Informations système
echo "OS:" $(uname -a)
echo "Python:" $(python --version)
echo "Tesseract:" $(tesseract --version 2>&1 | head -1)

# Dépendances Python
cd backend
source venv/bin/activate
pip list | grep -E "PIL|pytesseract|numpy|opencv"

# Logs complets
cat backend.log
```

Incluez ces informations dans votre rapport de bug.
