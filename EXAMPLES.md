# Exemples de données pour tester le chatbot RAG

## Scénario 1: Documentation d'entreprise

### Données à insérer:
```
# Manuel de l'employé - TechCorp

## Congés et absences

### Congés payés
- Tous les employés ont droit à 25 jours de congés payés par an
- Les congés doivent être demandés au moins 2 semaines à l'avance
- Maximum 10 jours consécutifs sauf autorisation spéciale
- Les congés non pris ne peuvent pas être reportés

### Congés maladie
- Présenter un certificat médical après 3 jours d'absence
- Prévenir votre manager avant 9h le premier jour
- Maximum 30 jours par an avec maintien de salaire

### Télétravail
- 2 jours de télétravail par semaine autorisés
- Doit être planifié avec votre manager
- Présence obligatoire le mardi (réunion d'équipe)

## Horaires de travail
- Du lundi au vendredi: 9h00 - 18h00
- Pause déjeuner: 12h00 - 13h00
- Horaires flexibles possibles avec accord du manager
- 35 heures par semaine

## Avantages
- Tickets restaurant: 9€ par jour travaillé
- Mutuelle d'entreprise: 80% pris en charge
- Prime de transport: 50% du pass Navigo
- Compte épargne temps
- Formation continue: budget de 1000€/an

## Contact RH
- Email: rh@techcorp.fr
- Téléphone: 01 23 45 67 89
- Bureau: 3ème étage, salle 302
- Horaires: 9h-12h et 14h-17h
```

### Questions à tester:
1. "Combien de jours de congés payés ai-je par an?"
2. "Puis-je faire du télétravail?"
3. "Quand dois-je donner un certificat médical?"
4. "Quels sont les horaires de travail?"
5. "Comment contacter les RH?"

---

## Scénario 2: FAQ Produit E-commerce

### Données à insérer:
```
# FAQ - Boutique ElectroMax

## Livraison

### Délais de livraison
- France métropolitaine: 2-3 jours ouvrés
- DOM-TOM: 5-7 jours ouvrés
- Europe: 4-6 jours ouvrés
- Suivi de colis disponible dans votre compte

### Frais de livraison
- Gratuite dès 50€ d'achat
- Moins de 50€: 5,90€
- Express (24h): 9,90€
- Point relais: 3,90€

## Retours et remboursements

### Politique de retour
- 30 jours pour retourner un produit
- Produit neuf, non utilisé, dans son emballage d'origine
- Frais de retour à votre charge (sauf produit défectueux)
- Remboursement sous 10 jours après réception

### Comment retourner un produit?
1. Connectez-vous à votre compte
2. Allez dans "Mes commandes"
3. Sélectionnez le produit à retourner
4. Imprimez l'étiquette de retour
5. Déposez le colis en point relais

## Paiement

### Moyens de paiement acceptés
- Carte bancaire (Visa, Mastercard, American Express)
- PayPal
- Virement bancaire
- Paiement en 3x sans frais dès 100€

### Sécurité
- Tous les paiements sont sécurisés SSL
- Protocole 3D Secure
- Aucune donnée bancaire n'est conservée

## Garantie

- Garantie légale: 2 ans
- Extension de garantie: +1 an disponible à l'achat
- Service après-vente: sav@electromax.fr
- Téléphone SAV: 0800 123 456 (gratuit)

## Contact
- Email: contact@electromax.fr
- Chat en ligne: 9h-19h du lundi au samedi
- Téléphone: 01 98 76 54 32
```

### Questions à tester:
1. "Quels sont les délais de livraison en France?"
2. "Comment retourner un produit?"
3. "Puis-je payer en plusieurs fois?"
4. "Combien de temps ai-je pour retourner un produit?"
5. "Comment contacter le service client?"

---

## Scénario 3: Documentation Technique

### Données à insérer:
```
# Guide d'utilisation - API REST v2.0

## Authentication

### Obtenir une clé API
1. Créez un compte sur https://dashboard.api.com
2. Allez dans "Paramètres" > "Clés API"
3. Cliquez sur "Générer une nouvelle clé"
4. Conservez votre clé en lieu sûr

### Authentification
Toutes les requêtes doivent inclure le header:
```
Authorization: Bearer VOTRE_CLE_API
```

## Endpoints disponibles

### GET /api/v2/users
Récupère la liste des utilisateurs
- Paramètres: page (int), limit (int, max 100)
- Rate limit: 1000 requêtes/heure
- Réponse: JSON avec tableau d'utilisateurs

### POST /api/v2/users
Crée un nouvel utilisateur
- Body: JSON avec name, email, password
- Validation: email unique, password min 8 caractères
- Réponse: 201 Created avec l'ID du nouvel utilisateur

### GET /api/v2/users/{id}
Récupère un utilisateur spécifique
- Paramètre: id (integer)
- Réponse: 200 OK avec les données utilisateur
- Erreur: 404 si utilisateur inexistant

### PUT /api/v2/users/{id}
Met à jour un utilisateur
- Body: JSON avec champs à modifier
- Réponse: 200 OK avec données mises à jour

### DELETE /api/v2/users/{id}
Supprime un utilisateur
- Nécessite rôle admin
- Réponse: 204 No Content

## Codes d'erreur

- 200: Succès
- 201: Créé
- 400: Requête invalide
- 401: Non authentifié
- 403: Non autorisé
- 404: Ressource non trouvée
- 429: Trop de requêtes (rate limit)
- 500: Erreur serveur

## Rate Limiting

- Free tier: 1000 requêtes/heure
- Pro tier: 10000 requêtes/heure
- Enterprise: illimité

## Webhooks

Configurez des webhooks pour recevoir des événements:
- user.created
- user.updated
- user.deleted

URL de configuration: https://dashboard.api.com/webhooks

## Support

- Documentation: https://docs.api.com
- Email: support@api.com
- Status page: https://status.api.com
```

### Questions à tester:
1. "Comment obtenir une clé API?"
2. "Quel est le rate limit pour le tier gratuit?"
3. "Comment créer un utilisateur?"
4. "Quels sont les codes d'erreur possibles?"
5. "Comment configurer un webhook?"

---

## Scénario 4: Restaurant Menu

### Données à insérer:
```
# Restaurant Le Gourmet - Menu

## Entrées (8€-14€)

### Salade César
Salade romaine, poulet grillé, croûtons, parmesan, sauce César
Allergènes: Gluten, Lactose, Œufs
Prix: 12€

### Soupe à l'oignon gratinée
Oignons caramélisés, bouillon de bœuf, croûtons, gruyère
Allergènes: Gluten, Lactose
Prix: 9€

### Carpaccio de bœuf
Fines tranches de bœuf, roquette, parmesan, huile de truffe
Allergènes: Lactose
Prix: 14€

## Plats (18€-28€)

### Steak frites maison
Entrecôte de bœuf (250g), frites maison, sauce au choix
Cuisson: saignant, à point, bien cuit
Sauces: poivre, roquefort, béarnaise
Prix: 22€

### Saumon grillé
Pavé de saumon, légumes de saison, sauce citron
Allergènes: Poisson
Prix: 24€

### Risotto aux champignons (V)
Riz arborio, champignons de saison, parmesan, truffe
Allergènes: Lactose
Prix: 18€

## Desserts (7€-9€)

### Fondant au chocolat
Servi tiède avec glace vanille
Allergènes: Gluten, Lactose, Œufs
Prix: 8€

### Tarte tatin
Pommes caramélisées, pâte feuilletée, crème fraîche
Allergènes: Gluten, Lactose
Prix: 7€

### Crème brûlée
Vanille de Madagascar, sucre caramélisé
Allergènes: Lactose, Œufs
Prix: 7€

## Boissons

### Vins (verre/bouteille)
- Côtes du Rhône rouge: 6€/24€
- Chablis blanc: 7€/28€
- Champagne: 12€/55€

### Sans alcool
- Eau minérale: 3€
- Jus de fruits: 4€
- Café/Thé: 2,50€

## Informations pratiques

### Horaires
- Déjeuner: 12h-14h30
- Dîner: 19h-22h30
- Fermé le dimanche

### Réservation
- Téléphone: 01 42 86 97 52
- Email: contact@legourmet.fr
- En ligne: www.legourmet.fr/reserver

### Menu du jour
Du lundi au vendredi midi: 16€
Entrée + Plat ou Plat + Dessert
```

### Questions à tester:
1. "Quels sont les plats végétariens?"
2. "Combien coûte le steak frites?"
3. "Y a-t-il un menu du jour?"
4. "Quels sont les horaires d'ouverture?"
5. "Comment réserver une table?"

---

## Instructions d'utilisation

1. **Choisissez un scénario** parmi ceux proposés ci-dessus
2. **Copiez les données** dans la zone de texte manuel du chatbot
3. **Cliquez sur "Ajouter"** pour indexer les données
4. **Posez les questions** de test listées pour vérifier le fonctionnement
5. **Testez vos propres questions** pour évaluer la qualité des réponses

## Conseils pour de meilleurs résultats

- Structurez bien vos documents avec des titres et sections
- Utilisez des listes à puces pour les informations importantes
- Incluez des exemples concrets
- Répétez les informations clés de différentes manières
- Ajoutez du contexte autour des données techniques

## Métriques de qualité

Une bonne réponse du chatbot devrait:
✅ Répondre directement à la question
✅ Utiliser les informations de la base de connaissances
✅ Être concise et claire
✅ Citer les sources utilisées
✅ Indiquer quand l'information n'est pas disponible
