# 📊 Guide du Backoffice - Chatbot RAG

## Vue d'ensemble

Le backoffice permet de gérer, configurer et monitorer votre système de chatbot RAG. Interface complète pour les administrateurs avec dashboard, analytics, et paramétrage avancé.

## 🔐 Accès

Ouvrez `frontend/admin.html` dans votre navigateur après avoir démarré le backend.

```
http://localhost:3000/admin.html
```

## 📋 Fonctionnalités

### 1. 📊 Dashboard

Vue d'ensemble de l'activité du chatbot.

**KPIs Principaux:**
- **Total Documents**: Nombre de documents indexés
- **Requêtes Totales**: Nombre de questions posées
- **Temps Moyen**: Temps de réponse moyen
- **Fiabilité**: Score de qualité moyen des réponses

**Graphiques:**
- Requêtes par jour (7 derniers jours)
- Temps de réponse (10 dernières requêtes)

**Activité Récente:**
- Liste des dernières actions
- Documents ajoutés
- Requêtes effectuées

### 2. 📥 Gestion de l'Ingestion

**Statistiques d'extraction:**
- Utilisation OCR (Tesseract)
- Utilisation Vision (LLaVA)
- Utilisation Mode Hybride

**Upload en masse:**
- Sélectionnez plusieurs fichiers
- Traitement par batch
- Barre de progression

**Liste des documents:**
- Source et méthode d'extraction
- Nombre de chunks
- Date d'ajout
- Actions (voir/supprimer)

### 3. ⚙️ Paramètres RAG

Configuration complète du système RAG.

#### Chunking
- **Taille des chunks**: Nombre de mots par chunk (100-2000)
- **Overlap**: Chevauchement entre chunks (0-500)
- **Aperçu visuel**: Visualisation du découpage

**Recommandations:**
- Documents courts: 300-400 mots
- Documents longs: 500-700 mots
- Overlap: 10-15% de la taille du chunk

#### Recherche Sémantique
- **Nombre de résultats**: Documents retournés (1-10)
- **Seuil de similarité**: Score minimum (0-1)
- **Réordonner les résultats**: Active le re-ranking

#### Embeddings
- **Modèle**: Choix du modèle d'embeddings
  - Multilingual MiniLM (recommandé pour français)
  - All MiniLM L6 (rapide)
  - MPNet Base (précis)

#### LLM
- **Modèle Ollama**: llama3.2, mistral, llama3
- **Température**: Créativité (0 = strict, 1 = créatif)
- **Tokens max**: Longueur maximale de réponse

#### Détection Intelligente
- **Seuil densité texte**: % pour choisir OCR
- **Seuil complexité**: % pour choisir Vision
- **Forcer méthode**: Override automatique

#### Système
- **Cache**: Activer/désactiver le cache
- **Niveau de logs**: DEBUG, INFO, WARNING, ERROR
- **Taille max fichier**: Limite upload (MB)

**Actions:**
- 💾 Enregistrer les paramètres
- 🔄 Réinitialiser aux valeurs par défaut
- 📤 Exporter la configuration

### 4. 📈 Analytics & KPIs

Analyse détaillée des performances.

**Tableau des requêtes:**
- Date et heure
- Question posée
- ⏱️ Temps de réponse
- 🎫 Tokens utilisés
- 🎯 Fiabilité (score 0-100)
- 📚 Nombre de sources
- Actions (voir détails)

**Filtrage:**
- Par période (date de début → date de fin)

**Métriques de Performance:**
- Temps minimum/maximum/médiane
- Distribution des temps de réponse

**Utilisation des Tokens:**
- Total consommé
- Moyenne par requête
- Maximum par requête

**Analyse de Fiabilité:**
- Score moyen
- Nombre de réponses excellentes (>80%)
- Nombre de réponses faibles (<50%)

### 5. 📚 Base de Connaissances

Gestion de la base vectorielle.

**Statistiques:**
- Taille de la base (en MB/GB)
- Nombre de vecteurs stockés
- Dimensions des vecteurs

**Actions de maintenance:**
- ⚡ **Optimiser**: Compacter et optimiser la DB
- 🔄 **Reconstruire l'index**: Réindexer tous les documents
- 📤 **Exporter**: Sauvegarder la base
- 🗑️ **Vider**: Supprimer tous les documents

## 🎯 Score de Fiabilité

Le score de fiabilité (0-100%) est calculé automatiquement pour chaque réponse :

**Critères (40 points):**
- Nombre de sources utilisées
- Plus de sources = meilleur score
- Maximum: 3 sources = 40 points

**Longueur de réponse (30 points):**
- >100 mots: 30 points
- 50-100 mots: 20 points
- 20-50 mots: 10 points
- <20 mots: 0 points

**Certitude (30 points):**
- Mots de certitude (selon, indique, confirme): +10 points chacun
- Mots d'incertitude (peut-être, ne sais pas): -25 points

**Interprétation:**
- 🟢 80-100%: Excellente fiabilité
- 🟡 50-79%: Fiabilité moyenne
- 🔴 0-49%: Faible fiabilité

## 📊 KPIs Affichés dans le Chat

Chaque réponse du chatbot affiche désormais:

- ⏱️ **Temps de réponse**: Durée du traitement
- 🎯 **Fiabilité**: Score de qualité
- 📚 **Sources**: Nombre de documents utilisés
- 🎫 **Tokens**: Tokens consommés (si disponible)

## 🔧 Configuration Recommandée

### Pour documents courts (emails, notes)
```
Chunk size: 300 mots
Overlap: 30 mots
N results: 5
```

### Pour documents longs (rapports, livres)
```
Chunk size: 600 mots
Overlap: 60 mots
N results: 3
```

### Pour précision maximale
```
Chunk size: 400 mots
Overlap: 50 mots
N results: 5
Similarity threshold: 0.7
Rerank: Activé
```

### Pour vitesse maximale
```
Chunk size: 500 mots
Overlap: 30 mots
N results: 2
Similarity threshold: 0.4
Rerank: Désactivé
```

## 🚀 Utilisation Typique

### Scénario 1: Ajout de nouveaux documents
1. Allez dans **Ingestion**
2. Sélectionnez vos fichiers
3. Cliquez sur "Uploader les fichiers"
4. Suivez la progression
5. Vérifiez les stats d'extraction

### Scénario 2: Optimisation des performances
1. Allez dans **Analytics**
2. Analysez les temps de réponse
3. Si trop lents:
   - Réduisez `n_results`
   - Augmentez `similarity_threshold`
   - Désactivez le re-ranking
4. Testez et ajustez

### Scénario 3: Amélioration de la qualité
1. Regardez les scores de fiabilité
2. Si faibles:
   - Ajoutez plus de documents
   - Réduisez `similarity_threshold`
   - Augmentez `n_results`
   - Activez le re-ranking
3. Testez et validez

### Scénario 4: Maintenance régulière
1. **Hebdomadaire**:
   - Consulter les analytics
   - Vérifier les erreurs dans les logs
   
2. **Mensuel**:
   - Optimiser la base de données
   - Exporter la configuration
   - Sauvegarder la base

3. **Trimestriel**:
   - Reconstruire l'index
   - Nettoyer les documents obsolètes
   - Réévaluer les paramètres

## 📝 Logs et Debugging

**Niveaux de logs:**
- **DEBUG**: Tout (développement)
- **INFO**: Événements importants (production)
- **WARNING**: Problèmes non critiques
- **ERROR**: Erreurs uniquement

**Consulter les logs:**
```bash
# Backend logs
tail -f backend/rag_chatbot.log

# Logs en temps réel
# Ouvrez la console du navigateur (F12)
```

## 🔒 Sécurité

**Important pour la production:**

1. **Ajouter une authentification**
   ```python
   # Dans admin_routes.py
   from fastapi import Depends, HTTPException, status
   from fastapi.security import HTTPBasic, HTTPBasicCredentials
   
   security = HTTPBasic()
   
   def verify_admin(credentials: HTTPBasicCredentials = Depends(security)):
       # Vérifier credentials
       pass
   ```

2. **Limiter l'accès**
   - Restreindre les IPs autorisées
   - Utiliser HTTPS en production
   - Séparer frontend admin du frontend public

3. **Logs d'audit**
   - Logger toutes les modifications
   - Tracer qui a fait quoi et quand

## 🐛 Problèmes Courants

### Les KPIs ne s'affichent pas
- Vérifiez que le backend est bien démarré
- Ouvrez la console (F12) pour voir les erreurs
- Vérifiez l'endpoint `/admin/dashboard`

### Erreur 404 sur /admin/*
- Les routes admin ne sont pas incluses
- Vérifiez que `admin_routes.py` est bien importé dans `app.py`

### Statistiques à zéro
- Aucune requête n'a été faite depuis le démarrage
- Les stats sont en mémoire (perdues au redémarrage)
- Solution: implémenter persistance en base de données

### Graphiques ne s'affichent pas
- Chart.js n'est pas chargé
- Vérifiez la console pour erreurs JavaScript
- Vérifiez la CDN Chart.js

## 📚 Ressources

- [Documentation ChromaDB](https://docs.trychroma.com)
- [Guide Sentence Transformers](https://www.sbert.net)
- [Documentation Ollama](https://ollama.ai/docs)

## 🎓 Prochaines Améliorations

- [ ] Persistance des analytics en base de données
- [ ] Export CSV/Excel des analytics
- [ ] Alertes automatiques (temps lent, fiabilité faible)
- [ ] Comparaison de différentes configurations
- [ ] A/B testing des paramètres
- [ ] Dashboard temps réel avec WebSocket
- [ ] Gestion multi-utilisateurs
- [ ] Audit logs complets

---

**Le backoffice vous donne un contrôle total sur votre chatbot RAG ! 🎛️✨**
