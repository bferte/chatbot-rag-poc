# 🧠 Guide de la Détection Intelligente de Contenu

## Vue d'ensemble

Le système analyse automatiquement chaque image/PDF pour choisir le meilleur outil d'extraction :

- **Tesseract OCR** → Pour documents principalement textuels
- **LLaVA Vision** → Pour images complexes avec contenu visuel
- **Mode Hybride** → Combinaison des deux pour contenu mixte

## 🎯 Comment ça marche ?

### Analyse automatique

Quand vous uploadez une image ou un PDF, le système calcule :

1. **Densité de texte** (0-100%)
   - % de surface de l'image occupée par du texte

2. **Complexité visuelle** (0-100%)
   - Diversité des couleurs
   - Gradients et variations
   - Éléments graphiques

3. **Structure du document**
   - Détection de tableaux, colonnes
   - Organisation en blocs

4. **Longueur du texte estimée**
   - Nombre de caractères détectables

### Décision automatique

| Type de contenu | Méthode | Pourquoi |
|----------------|---------|----------|
| 📄 Facture, lettre, article scanné | **OCR** | Haute densité textuelle, structure claire |
| 🖼️ Photo avec légende | **Vision** | Contenu visuel dominant, peu de texte |
| 📊 Infographie | **Hybride** | Graphiques + texte important |
| 📈 Graphique avec labels | **Hybride** | Données visuelles + annotations |
| 🎨 Logo, design | **Vision** | Presque pas de texte, contexte visuel crucial |
| 📋 Formulaire, tableau | **OCR** | Structure préservée, texte organisé |

## 📋 Installation de LLaVA

### Option 1: Installation simple (recommandé)
```bash
ollama pull llava
```

### Option 2: Modèle plus léger
```bash
ollama pull llava:7b  # Version 7B (plus rapide)
```

### Option 3: Modèle plus puissant
```bash
ollama pull llava:13b  # Version 13B (meilleure qualité)
```

### Vérifier l'installation
```bash
ollama list
# Vous devriez voir "llava" dans la liste
```

### Tester LLaVA
```bash
ollama run llava
# Puis uploadez une image pour tester
```

## 🔧 Configuration et Personnalisation

### Ajuster les seuils de décision

Éditez `backend/content_detector.py` :

```python
# Ligne ~14-16
self.TEXT_DENSITY_THRESHOLD = 0.3      # 30% de texte → défaut
self.MIN_TEXT_LENGTH = 100             # Minimum 100 caractères
self.VISUAL_COMPLEXITY_THRESHOLD = 0.5  # Complexité visuelle
```

**Exemples d'ajustements :**

- **Pour favoriser OCR** (documents principalement textuels) :
  ```python
  self.TEXT_DENSITY_THRESHOLD = 0.2  # Moins strict
  ```

- **Pour favoriser Vision** (images complexes) :
  ```python
  self.VISUAL_COMPLEXITY_THRESHOLD = 0.3  # Plus sensible
  ```

- **Pour plus de mode hybride** :
  ```python
  self.TEXT_DENSITY_THRESHOLD = 0.15
  self.VISUAL_COMPLEXITY_THRESHOLD = 0.25
  ```

## 📊 Exemples de résultats

### Exemple 1: Facture scannée
```
📊 Analyse de l'image: facture.png
   Méthode recommandée: OCR
   Confiance: 90%
   Raison: 📄 Document à forte densité textuelle détecté
   
Métriques:
   - Densité texte: 65%
   - Complexité visuelle: 15%
   - Texte détecté: 1250 caractères
   - Structure: Oui (tableau)
```

### Exemple 2: Photo de produit avec description
```
📊 Analyse de l'image: produit.jpg
   Méthode recommandée: VISION
   Confiance: 85%
   Raison: 🖼️ Image complexe avec contenu visuel dominant
   
Métriques:
   - Densité texte: 8%
   - Complexité visuelle: 78%
   - Texte détecté: 45 caractères
   - Structure: Non
```

### Exemple 3: Infographie marketing
```
📊 Analyse de l'image: infographie.png
   Méthode recommandée: HYBRID
   Confiance: 80%
   Raison: 🔀 Contenu hybride (texte + visuel) détecté
   
Métriques:
   - Densité texte: 25%
   - Complexité visuelle: 62%
   - Texte détecté: 450 caractères
   - Structure: Oui
```

## 🎯 Cas d'usage

### 1. Documents administratifs → OCR
- Factures
- Contrats
- Lettres officielles
- Formulaires
- Tickets de caisse
- **Avantage:** Texte précis, mise en page préservée

### 2. Contenu marketing → Vision ou Hybride
- Affiches publicitaires
- Brochures
- Catalogues produits
- Présentations visuelles
- **Avantage:** Comprend le contexte visuel et le message

### 3. Documentation technique → Hybride
- Schémas annotés
- Diagrammes
- Captures d'écran
- Graphiques avec légendes
- **Avantage:** Texte précis + explication du visuel

### 4. Réseaux sociaux → Vision
- Posts Instagram
- Stories
- Memes
- Photos légendées
- **Avantage:** Contexte culturel et visuel

## 🔍 Debug et Analyse

### Activer les logs détaillés

Dans `backend/app.py`, ajoutez :
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

### Tester manuellement la détection

```python
from content_detector import ContentDetector

detector = ContentDetector()
result = detector.analyze_content("mon_image.jpg")

print(f"Méthode: {result['method']}")
print(f"Confiance: {result['confidence']}")
print(f"Métriques: {result['metrics']}")
print(f"Raison: {result['recommendation']}")
```

### Endpoint de test

```bash
# Tester avec curl
curl -X POST http://localhost:8000/ingest/file \
  -F "file=@mon_image.jpg" \
  -v
```

Regardez les logs du backend pour voir l'analyse détaillée.

## ⚡ Performance

### Temps de traitement typiques

| Méthode | Temps moyen | Qualité |
|---------|-------------|---------|
| OCR seul | 1-3 sec | ⭐⭐⭐⭐ |
| Vision seul | 10-30 sec | ⭐⭐⭐⭐⭐ |
| Hybride | 15-35 sec | ⭐⭐⭐⭐⭐ |

### Optimisations possibles

1. **Réduire la résolution des images** avant analyse :
   ```python
   # Dans content_detector.py
   image = image.resize((1024, 768))  # Redimensionner
   ```

2. **Paralléliser les analyses** pour plusieurs images :
   ```python
   from concurrent.futures import ThreadPoolExecutor
   ```

3. **Cacher les résultats** d'analyse :
   ```python
   # Garder en mémoire pour éviter de réanalyser
   ```

## 🐛 Problèmes courants

### LLaVA ne fonctionne pas

**Symptôme:**
```
⚠️  LLaVA non disponible, fallback sur OCR
```

**Solutions:**
1. Installer LLaVA: `ollama pull llava`
2. Vérifier qu'Ollama est démarré: `ollama serve`
3. Tester: `ollama run llava`

### Détection incorrecte

**Problème:** L'outil choisi n'est pas optimal

**Solutions:**
1. Ajuster les seuils dans `content_detector.py`
2. Forcer une méthode spécifique (voir ci-dessous)
3. Signaler le cas pour améliorer l'algorithme

### Forcer une méthode spécifique

Modifier `document_processor.py` :

```python
def process_image_intelligent(self, file_path: str, force_method: str = None):
    if force_method:
        # Forcer OCR
        if force_method == 'ocr':
            return self._extract_with_ocr(file_path)
        # Forcer Vision
        elif force_method == 'vision':
            return self.detector.extract_with_llava(file_path)
    
    # ... reste du code normal
```

## 📈 Statistiques d'utilisation

### Voir les stats via l'API

```bash
curl http://localhost:8000/stats
```

Réponse :
```json
{
  "total_documents": 45,
  "extraction_stats": {
    "ocr_count": 28,
    "vision_count": 12,
    "hybrid_count": 5,
    "llava_available": true
  }
}
```

### Interpréter les stats

- **ocr_count élevé** → Beaucoup de documents textuels
- **vision_count élevé** → Contenu visuel dominant
- **hybrid_count élevé** → Documents riches et variés

## 🎓 Bonnes pratiques

### 1. Qualité des images

- **Résolution:** 150-300 DPI pour OCR
- **Format:** PNG ou JPEG
- **Contraste:** Bon contraste texte/fond
- **Taille:** < 5MB pour rapidité

### 2. Pour de meilleurs résultats OCR

- Scanner les documents plutôt que les photographier
- Éviter les angles de prise de vue
- Bonne luminosité uniforme
- Texte horizontal (pas incliné)

### 3. Pour de meilleurs résultats Vision

- Images haute résolution
- Contexte visible
- Pas trop de compression JPEG
- Éclairage naturel

### 4. Mode hybride optimal

- Infographies bien structurées
- Graphiques avec légendes claires
- Diagrammes annotés
- Présentations visuelles

## 🚀 Évolutions futures

Prochaines améliorations prévues :

- [ ] Support de modèles vision alternatifs (GPT-4 Vision, Claude Vision)
- [ ] Cache intelligent des analyses
- [ ] Traitement par batch d'images
- [ ] Support vidéo (extraction frames + analyse)
- [ ] OCR avec correction orthographique
- [ ] Détection de langue automatique
- [ ] Rotation automatique des images

## 📞 Support

Pour toute question sur la détection intelligente :

1. Consultez les logs détaillés du backend
2. Testez manuellement avec le script de debug
3. Ajustez les seuils selon vos besoins
4. Partagez vos cas d'usage pour améliorer l'algorithme

---

**La détection intelligente rend votre chatbot RAG vraiment intelligent ! 🧠✨**
