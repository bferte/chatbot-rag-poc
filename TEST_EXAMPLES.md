# 🧪 Exemples de test pour la détection intelligente

## Comment tester la détection intelligente

### Méthode 1: Via l'interface web
1. Démarrez le backend et le frontend
2. Uploadez une image via l'interface
3. Regardez les logs du backend pour voir l'analyse

### Méthode 2: Script de test
```bash
cd chatbot-rag-poc
python test_detection.py chemin/vers/image.jpg
```

### Méthode 3: Test programmatique
```python
from backend.content_detector import ContentDetector

detector = ContentDetector()
result = detector.analyze_content("mon_image.jpg")
print(result)
```

## 📋 Types d'images recommandées pour tester

### 1. Documents textuels (devrait choisir OCR)

**Facture:**
- Beaucoup de texte structuré
- Tableaux et colonnes
- Peu d'éléments visuels
- **Attendu:** OCR avec 85-95% de confiance

**Lettre officielle:**
- Texte dense en paragraphes
- Mise en page simple
- Noir et blanc ou peu de couleurs
- **Attendu:** OCR avec 90-95% de confiance

**Article de journal scanné:**
- Colonnes de texte
- Peut avoir des images mais dominé par le texte
- **Attendu:** OCR ou Hybride selon le nombre d'images

### 2. Images complexes (devrait choisir Vision)

**Photo de produit avec légende:**
- Photo haute résolution
- Peu de texte (nom, prix)
- Contexte visuel important
- **Attendu:** Vision avec 80-90% de confiance

**Meme ou image des réseaux sociaux:**
- Texte stylisé sur image
- Contexte culturel/visuel crucial
- Peu de texte en proportion
- **Attendu:** Vision avec 75-85% de confiance

**Œuvre d'art avec titre:**
- Image complexe
- Très peu de texte
- Contexte visuel dominant
- **Attendu:** Vision avec 85-95% de confiance

### 3. Contenu hybride (devrait choisir Hybride)

**Infographie:**
- Graphiques et illustrations
- Texte explicatif important
- Mise en page créative
- **Attendu:** Hybride avec 75-85% de confiance

**Graphique Excel avec légendes:**
- Graphiques en barre/ligne/camembert
- Axes et labels textuels
- Données visuelles ET textuelles importantes
- **Attendu:** Hybride avec 80-90% de confiance

**Capture d'écran annotée:**
- Interface logicielle
- Annotations textuelles
- Contexte visuel de l'UI important
- **Attendu:** Hybride avec 70-80% de confiance

**Diagramme technique:**
- Schémas et flèches
- Labels et légendes
- Structure visuelle + explications texte
- **Attendu:** Hybride avec 75-85% de confiance

## 🎯 Créer vos propres images de test

### Outil 1: Canva (gratuit)
1. Créez un compte sur canva.com
2. Créez différents types de documents:
   - Facture (template disponible)
   - Infographie
   - Post Instagram
   - Présentation
3. Exportez en PNG ou JPG
4. Testez avec le système

### Outil 2: Google Docs/Slides
1. Créez un document texte dense
2. Téléchargez en PDF
3. Convertissez en image avec un outil en ligne
4. Testez

### Outil 3: Captures d'écran
- Facture en ligne → Capture d'écran
- Article web → Capture d'écran
- Dashboard → Capture d'écran
- Testez directement

## 📊 Interprétation des résultats

### Bon résultat OCR
```
📊 Analyse de l'image: facture.png
   Méthode recommandée: OCR
   Confiance: 90%
   
Métriques:
   • Densité de texte: 65%        ← Élevé ✓
   • Complexité visuelle: 15%     ← Faible ✓
   • Texte détecté: 1250 caractères  ← Beaucoup ✓
   • Structure: Oui ✓
```

### Bon résultat Vision
```
📊 Analyse de l'image: photo.jpg
   Méthode recommandée: VISION
   Confiance: 85%
   
Métriques:
   • Densité de texte: 8%         ← Faible ✓
   • Complexité visuelle: 78%     ← Élevé ✓
   • Texte détecté: 45 caractères    ← Peu ✓
   • Structure: Non ✓
```

### Bon résultat Hybride
```
📊 Analyse de l'image: infographie.png
   Méthode recommandée: HYBRID
   Confiance: 80%
   
Métriques:
   • Densité de texte: 25%        ← Moyen ✓
   • Complexité visuelle: 62%     ← Élevé ✓
   • Texte détecté: 450 caractères   ← Modéré ✓
   • Structure: Oui ✓
```

## 🔧 Si les résultats ne sont pas optimaux

### Cas 1: Infographie détectée comme OCR
**Problème:** Trop de texte détecté, complexité visuelle sous-estimée

**Solution:**
```python
# Dans content_detector.py
self.TEXT_DENSITY_THRESHOLD = 0.35  # Augmenter de 0.3 à 0.35
self.VISUAL_COMPLEXITY_THRESHOLD = 0.4  # Baisser de 0.5 à 0.4
```

### Cas 2: Document texte détecté comme Vision
**Problème:** Texte mal détecté, complexité surestimée

**Solution:**
- Améliorer la qualité de l'image (résolution, contraste)
- Vérifier que Tesseract fonctionne bien
- Ajuster: `self.TEXT_DENSITY_THRESHOLD = 0.25`

### Cas 3: Pas assez de mode Hybride
**Problème:** Soit OCR soit Vision, jamais Hybride

**Solution:**
```python
# Élargir la zone de détection hybride
self.TEXT_DENSITY_THRESHOLD = 0.2  # Réduire
self.VISUAL_COMPLEXITY_THRESHOLD = 0.3  # Réduire
```

## 📈 Benchmarks attendus

Sur un ensemble de 100 images variées:

| Type | Proportion | Précision attendue |
|------|-----------|-------------------|
| Documents OCR | 40-50% | 85-95% |
| Images Vision | 30-40% | 75-90% |
| Contenu Hybride | 15-25% | 70-85% |

**Précision** = Le système choisit la méthode que vous auriez choisie manuellement

## 🎓 Exercices pratiques

### Exercice 1: Collection variée
1. Téléchargez 10 images de types différents
2. Prédisez quelle méthode sera choisie
3. Testez avec le script
4. Comparez vos prédictions

### Exercice 2: Ajustement des seuils
1. Trouvez une image mal classée
2. Analysez les métriques
3. Ajustez les seuils
4. Re-testez
5. Documentez le changement

### Exercice 3: Cas limites
Testez avec:
- Logo avec slogan
- Menu de restaurant
- Carte de visite
- Ticket de caisse
- Page Wikipedia

## 🏆 Cas d'usage réels réussis

### E-commerce
- **Photos produits** → Vision (contexte produit)
- **Fiches techniques** → OCR (spécifications)
- **Catalogues** → Hybride (photos + descriptions)

### Administratif
- **Factures** → OCR (extraction précise)
- **Contrats** → OCR (texte légal)
- **Formulaires** → OCR (structure préservée)

### Marketing
- **Affiches** → Vision (impact visuel)
- **Brochures** → Hybride (visuels + texte)
- **Posts sociaux** → Vision (contexte)

### Technique
- **Schémas** → Hybride (visuel + annotations)
- **Documentation** → OCR (texte technique)
- **Screenshots UI** → Hybride (interface + texte)

## 📞 Partager vos résultats

Si vous testez le système, partagez:
- Types d'images testées
- Précision obtenue
- Ajustements effectués
- Cas difficiles rencontrés

Cela aide à améliorer l'algorithme pour tout le monde !

---

**Bon test ! 🧪✨**
