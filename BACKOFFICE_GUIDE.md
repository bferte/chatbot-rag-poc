# 📊 Guide du Back-Office RAG

## Vue d'ensemble

Le back-office vous permet de:
- **⚙️ Configurer** tous les paramètres du système RAG
- **📊 Surveiller** les performances en temps réel avec des KPIs
- **📝 Analyser** l'historique des requêtes
- **🎯 Optimiser** la qualité des réponses

## 🚀 Accès au Back-Office

### Depuis le chat principal
Cliquez sur l'icône ⚙️ en haut à droite du chat

### URL directe
```
http://localhost:3000/admin.html
```

---

## ⚙️ Section Configuration

### 📄 Chunking (Découpage du texte)

**Taille du Chunk (mots)**
- **Valeur par défaut:** 500 mots
- **Fourchette:** 100-2000
- **Impact:** 
  - ⬆️ Plus grand = Plus de contexte mais recherche moins précise
  - ⬇️ Plus petit = Recherche plus précise mais moins de contexte
- **Recommandations:**
  - **Documents techniques:** 300-400 (informations denses)
  - **Articles généraux:** 500-700 (équilibre)
  - **Longues descriptions:** 800-1000 (contexte important)

**Overlap (Chevauchement)**
- **Valeur par défaut:** 50 mots
- **Fourchette:** 0-500
- **Impact:** Évite de couper les phrases/concepts importants
- **Recommandations:**
  - **Minimum:** 10% de la taille du chunk
  - **Optimal:** 15-20% de la taille du chunk
  - **Exemple:** Pour chunk de 500 → overlap de 75-100

**Stratégie**
- **Fixed (Taille fixe):** Découpe basée sur le nombre de mots
- **Semantic:** Découpe selon le sens (futur)
- **Sentence:** Découpe par phrases (futur)

---

### 🔍 Recherche Sémantique

**Nombre de résultats**
- **Valeur par défaut:** 3
- **Fourchette:** 1-20
- **Impact sur:**
  - **Qualité:** Plus de résultats = plus de contexte
  - **Performance:** Plus de résultats = plus lent
  - **Coût:** Plus de résultats = plus de tokens
- **Recommandations:**
  - **Questions simples:** 2-3 résultats
  - **Questions complexes:** 4-6 résultats
  - **Recherche exhaustive:** 8-10 résultats

**Seuil de similarité**
- **Valeur par défaut:** 0.5 (50%)
- **Fourchette:** 0-1
- **Impact:** Filtre les résultats peu pertinents
- **Recommandations:**
  - **Large:** 0.3-0.4 (accepte plus de résultats)
  - **Équilibré:** 0.5-0.6 (bon compromis)
  - **Strict:** 0.7-0.8 (seulement haute pertinence)

**Type de recherche**
- **Similarity:** Recherche par similarité pure
- **MMR:** Maximum Marginal Relevance (diversité)
- **Hybrid:** Combinaison des deux (futur)

---

### 🤖 Configuration du LLM

**Modèle**
- **Llama 3.2** (2GB) - Rapide, léger, bon pour usage général
- **Mistral** (4GB) - Équilibre qualité/vitesse
- **Llama 3** (4.7GB) - Meilleure qualité, plus lent

**Température**
- **Valeur par défaut:** 0.1
- **Fourchette:** 0-2
- **Impact:**
  - **0:** Déterministe, réponses identiques
  - **0.1-0.3:** Peu de variation, précis
  - **0.5-0.7:** Créatif mais contrôlé
  - **1.0+:** Très créatif, imprévisible
- **Recommandations:**
  - **Chatbot factuel:** 0.1-0.2
  - **Assistant créatif:** 0.6-0.8
  - **Génération créative:** 1.0-1.5

**Tokens max**
- **Valeur par défaut:** 1000
- **Fourchette:** 100-4000
- **Impact:** Longueur maximale de la réponse
- **Recommandations:**
  - **Réponses courtes:** 500-800
  - **Réponses détaillées:** 1000-1500
  - **Analyses longues:** 2000-3000

**Timeout**
- **Valeur par défaut:** 60 secondes
- **Impact:** Temps d'attente maximum avant erreur
- **Recommandations:**
  - **Développement:** 120s
  - **Production:** 30-60s

---

### 🧠 Détection Intelligente

**Activer/Désactiver**
- Active la détection automatique OCR vs Vision
- Si désactivé → utilise toujours Tesseract OCR

**Seuil densité texte**
- **Valeur par défaut:** 0.3 (30%)
- **Impact:** % minimum de texte pour utiliser OCR
- **Ajustements:**
  - ⬆️ Augmenter = Plus souvent Vision
  - ⬇️ Diminuer = Plus souvent OCR

**Seuil complexité visuelle**
- **Valeur par défaut:** 0.5 (50%)
- **Impact:** Complexité minimum pour Vision
- **Ajustements:**
  - ⬆️ Augmenter = Plus strict pour Vision
  - ⬇️ Diminuer = Plus facile déclencher Vision

---

## 📊 Section Métriques & KPIs

### 📈 KPIs Principaux

**⚡ Temps de réponse moyen**
- Temps total de traitement d'une requête
- **Excellent:** < 1000ms
- **Bon:** 1000-3000ms
- **Acceptable:** 3000-10000ms
- **Lent:** > 10000ms

**🎯 Confiance moyenne**
- Score de pertinence des résultats (0-100%)
- **Très fiable:** 80-100%
- **Fiable:** 60-80%
- **Incertain:** 40-60%
- **Peu fiable:** < 40%

**🎫 Tokens utilisés**
- Nombre total de tokens consommés
- **Utile pour:** Estimation des coûts si migration vers API payante
- **Gratuit** avec Ollama mais bon pour tracking

**✅ Taux de succès**
- Pourcentage de requêtes sans erreur
- **Target:** > 95%
- **Si < 90%:** Vérifier config Ollama

### 📊 Statistiques détaillées

- **Total requêtes:** Nombre total de questions posées
- **Temps min/max:** Fourchette de performance
- **Tokens/requête:** Consommation moyenne
- **Sources/requête:** Nombre moyen de documents utilisés

---

## 📝 Section Historique

### Vue d'ensemble

Affiche les dernières requêtes avec leurs KPIs détaillés:

**Pour chaque requête:**
- ❓ **Question** posée par l'utilisateur
- 💬 **Réponse** générée (aperçu)
- ⚡ **Temps de réponse** avec code couleur
- 🎯 **Score de confiance** avec niveau
- 🎫 **Tokens utilisés**
- 📚 **Sources** consultées

### Filtres

**Limite d'affichage:**
- 10 dernières (rapide)
- 25 dernières (vue d'ensemble)
- 50 dernières (analyse détaillée)
- 100 dernières (historique complet)

### Actions

**🗑️ Effacer l'historique**
- Supprime toutes les métriques enregistrées
- ⚠️ Action irréversible
- Utile pour reset lors de changements de config

---

## 🎯 Guide d'Optimisation

### Problème: Réponses trop lentes

**Diagnostic:**
- Regarder les KPIs de temps de réponse
- Vérifier si > 5000ms régulièrement

**Solutions:**
1. **Réduire n_results** (passer de 5 à 3)
2. **Utiliser modèle plus léger** (Llama 3.2 au lieu de Llama 3)
3. **Réduire chunk_size** (passer de 800 à 500)
4. **Réduire max_tokens** (passer de 1500 à 800)

### Problème: Confiance faible

**Diagnostic:**
- Score de confiance souvent < 60%
- Réponses "Je ne trouve pas cette information"

**Solutions:**
1. **Augmenter n_results** (passer de 3 à 5)
2. **Baisser similarity_threshold** (passer de 0.6 à 0.4)
3. **Augmenter chunk_size** (plus de contexte)
4. **Vérifier qualité des documents** indexés

### Problème: Réponses imprécises

**Diagnostic:**
- Bonne confiance mais réponse à côté
- Mélange d'informations de plusieurs sources

**Solutions:**
1. **Réduire chunk_size** (être plus granulaire)
2. **Augmenter similarity_threshold** (être plus strict)
3. **Réduire n_results** (moins de "bruit")
4. **Baisser température** (plus déterministe)

### Problème: Trop de tokens

**Diagnostic:**
- Tokens/requête très élevés (> 2000)
- Coût élevé si migration vers API payante

**Solutions:**
1. **Réduire max_tokens** (limiter longueur réponse)
2. **Réduire n_results** (moins de contexte)
3. **Réduire chunk_size** (chunks plus petits)

---

## 💡 Bonnes Pratiques

### Configuration initiale
1. **Commencer avec valeurs par défaut**
2. **Tester avec 10-20 questions variées**
3. **Analyser les KPIs dans l'historique**
4. **Ajuster un paramètre à la fois**
5. **Re-tester et comparer**

### Monitoring régulier
- **Vérifier KPIs** au moins 1x/semaine
- **Analyser tendances** de performance
- **Identifier patterns** dans questions difficiles
- **Ajuster config** selon l'usage réel

### Avant changements majeurs
- **Noter la config actuelle**
- **Sauvegarder si possible**
- **Tester en environnement de dev**
- **Déployer progressivement**

### Tests A/B
1. Noter performance actuelle
2. Changer UN paramètre
3. Tester sur même questions
4. Comparer KPIs
5. Garder meilleure config

---

## 🔧 Dépannage

### Back-office ne charge pas

**Vérifier:**
```bash
# Backend démarré ?
curl http://localhost:8000

# Config existe ?
ls backend/rag_config.json

# Métriques existent ?
ls backend/metrics.json
```

### Modifications non sauvegardées

**Causes possibles:**
- Valeur hors limites
- Backend non accessible
- Erreur de validation

**Solution:**
- Vérifier console navigateur (F12)
- Regarder logs backend
- Essayer valeur dans fourchette

### KPIs à zéro

**Cause:**
- Aucune requête encore effectuée
- Métriques effacées

**Solution:**
- Poser quelques questions dans le chat
- Actualiser le back-office

---

## 📞 Support

Pour des questions sur le back-office:
- Consulter ce guide en premier
- Vérifier les logs backend
- Tester avec config par défaut
- Créer issue GitHub si bug

---

**Le back-office est votre tableau de bord pour un RAG optimal ! 🚀**
