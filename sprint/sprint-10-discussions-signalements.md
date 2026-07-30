# Sprint 10 — Discussions, commentaires & signalements

## Informations générales

| Attribut | Valeur |
|----------|--------|
| **Durée** | 2 semaines |
| **Phase** | Phase 2 — Communauté |
| **Priorité cahier des charges** | P1 / P2 |
| **Dépendances** | Sprint 6 (fiches jeux), Sprint 9 (fiches réutilisations), Sprint 1 (auth) |

## Objectif du sprint

Activer les interactions communautaires : commentaires sur les jeux de données et réutilisations, signalement de problèmes de qualité, et base pour les forums par jeu (P2).

## User Stories

### US-10.1 — Commentaires sur un jeu de données
**En tant qu'** utilisateur connecté,  
**Je veux** commenter un jeu de données,  
**Afin de** poser des questions ou partager des retours.

**Tâches :**
- Modèle `Comment` : polymorphique (dataset_id ou reuse_id), user_id, contenu, parent_id (réponses), statut (visible, masqué, supprimé), created_at
- Endpoints : `POST /datasets/{slug}/comments`, `GET /datasets/{slug}/comments`, `DELETE /comments/{id}`
- Section commentaires sur `/donnees/{slug}`
- Threading : réponses à un commentaire (1 niveau)
- Pagination des commentaires

### US-10.2 — Commentaires sur une réutilisation
**En tant qu'** utilisateur,  
**Je veux** commenter une réutilisation,  
**Afin d'** échanger avec l'auteur.

**Tâches :**
- Même modèle Comment avec `reuse_id`
- Section sur `/reutilisations/{slug}`

### US-10.3 — Signalement de problèmes
**En tant qu'** utilisateur,  
**Je veux** signaler un problème de qualité ou une erreur,  
**Afin que** les producteurs ou admins corrigent les données.

**Tâches :**
- Modèle `Report` : type (qualité_données, erreur_métadonnées, lien_cassé, contenu_inapproprié, autre), cible (dataset, reuse, comment), description, user_id, statut (ouvert, en_cours, résolu, rejeté), created_at
- Endpoint : `POST /reports`
- Bouton « Signaler un problème » sur fiche dataset et réutilisation
- Formulaire modal : type + description

### US-10.4 — Forum par jeu de données (P2 — base)
**En tant que** réutilisateur,  
**Je veux** un espace de discussion dédié par jeu,  
**Afin d'** approfondir les échanges techniques.

**Tâches :**
- Onglet « Discussions » sur la fiche dataset (extension des commentaires)
- Tri par date ou popularité
- Marquer une réponse comme « solution » (producteur ou admin)
- Si capacité insuffisante : reporter fonctionnalité avancée au Sprint 12

### US-10.5 — Anti-spam et modération basique
**En tant qu'** administrateur,  
**Je veux** des garde-fous contre le spam,  
**Afin de** maintenir un espace sain.

**Tâches :**
- Rate limiting : max 10 commentaires / heure / user
- Filtre mots interdits basique (liste configurable admin)
- Signalement automatique si > 3 reports sur même cible

## Critères d'acceptation

- [ ] Un utilisateur connecté peut poster un commentaire sur un jeu publié
- [ ] Les visiteurs non connectés voient les commentaires mais ne peuvent pas poster
- [ ] Un utilisateur peut signaler un problème avec type et description
- [ ] L'auteur peut supprimer son propre commentaire
- [ ] L'admin peut masquer un commentaire inapproprié
- [ ] Les commentaires masqués ne sont plus visibles publiquement
- [ ] Le rate limiting bloque le spam de commentaires
- [ ] XSS : le contenu commentaire est sanitizé à l'affichage
- [ ] Tests : CRUD commentaires, signalements, permissions

## Livrables

- Système de commentaires (datasets + réutilisations)
- Signalements avec workflow statuts
- Interface signalement (modal)
- Rate limiting et sanitisation
- Tests sécurité XSS

## Lien Sprint 11

Les signalements et commentaires signalés alimentent la file de modération admin (Sprint 11).
