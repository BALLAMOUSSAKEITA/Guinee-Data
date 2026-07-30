# Sprint 9 — Réutilisations & galerie

## Informations générales

| Attribut | Valeur |
|----------|--------|
| **Durée** | 2 semaines |
| **Phase** | Phase 2 — Communauté |
| **Priorité cahier des charges** | P1 |
| **Dépendances** | Sprint 6 (fiches jeux de données), Sprint 1 (auth) |

## Objectif du sprint

Permettre aux utilisateurs de soumettre et présenter leurs applications, visualisations et services créés à partir des données publiques — animation de l'écosystème open data.

## User Stories

### US-9.1 — Soumission d'une réutilisation
**En tant qu'** développeur ou entrepreneur,  
**Je veux** soumettre mon application utilisant des données publiques,  
**Afin de** la valoriser et inspirer d'autres réutilisateurs.

**Tâches :**
- Modèle `Reuse` : titre, slug, description, url, image/capture, type (application, visualisation, analyse, autre), auteur_id, statut (brouillon, publié), created_at
- Modèle `ReuseDataset` (M2M) : liaison réutilisation ↔ jeux de données
- Endpoints : `POST /reuses`, `PATCH /reuses/{slug}`, `GET /reuses`
- Formulaire : `/reutilisations/nouvelle`
- Upload capture d'écran (optionnel)

### US-9.2 — Galerie de réutilisations
**En tant que** visiteur,  
**Je veux** parcourir les réutilisations existantes,  
**Afin de** découvrir comment les données sont exploitées.

**Tâches :**
- Page : `/reutilisations`
- Grille de cartes : image, titre, type, auteur, jeux associés
- Filtres : type, thématique (via jeux liés), recherche textuelle
- Pagination

### US-9.3 — Fiche réutilisation
**En tant que** visiteur,  
**Je veux** consulter le détail d'une réutilisation,  
**Afin de** accéder à l'application ou l'analyse.

**Tâches :**
- Page : `/reutilisations/{slug}`
- Lien externe vers l'application (nouvel onglet)
- Liste des jeux de données utilisés (liens vers fiches)
- Informations auteur

### US-9.4 — Association jeux de données
**En tant qu'** auteur de réutilisation,  
**Je veux** lier ma réutilisation à un ou plusieurs jeux,  
**Afin de** montrer quelles données j'utilise.

**Tâches :**
- Sélecteur multi-jeux dans le formulaire (autocomplete)
- Affichage sur la fiche jeu de données : « Réutilisations associées »
- Endpoint : `GET /datasets/{slug}/reuses`

### US-9.5 — Modération des réutilisations
**En tant qu'** administrateur,  
**Je veux** valider les réutilisations soumises,  
**Afin de** garantir la qualité de la galerie.

**Tâches :**
- Workflow similaire datasets : brouillon → en_attente → publié
- Interface admin : `/admin/reutilisations`
- Rejet avec motif

## Critères d'acceptation

- [ ] Un utilisateur connecté peut soumettre une réutilisation avec URL et description
- [ ] Au moins un jeu de données doit être associé
- [ ] La galerie `/reutilisations` n'affiche que les réutilisations publiées
- [ ] La fiche jeu de données liste les réutilisations liées
- [ ] L'admin peut approuver/rejeter une réutilisation
- [ ] Les liens externes s'ouvrent avec `rel="noopener noreferrer"`
- [ ] Le compteur « réutilisations » sur `/statistiques` est mis à jour
- [ ] Tests : CRUD réutilisations, association M2M

## Livrables

- Module réutilisations (API + front)
- Galerie et fiches détail
- Association bidirectionnelle dataset ↔ reuse
- Modération admin
- Section « Réutilisations » sur fiche dataset

## Extension P2 (Sprint 17+)

- Système de notation/likes pour les réutilisations
