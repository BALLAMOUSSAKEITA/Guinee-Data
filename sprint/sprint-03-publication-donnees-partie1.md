# Sprint 3 — Publication de données — Partie 1 (Métadonnées & ressources)

## Informations générales

| Attribut | Valeur |
|----------|--------|
| **Durée** | 2 semaines |
| **Phase** | Phase 1 — MVP |
| **Priorité cahier des charges** | P0 |
| **Dépendances** | Sprint 2 (organisations) |

## Objectif du sprint

Implémenter le cœur de la publication de jeux de données : formulaire de création avec métadonnées structurées et ajout de ressources (fichiers ou URLs distantes).

## User Stories

### US-3.1 — Création d'un jeu de données
**En tant qu'** producteur (contributor ou org_admin),  
**Je veux** créer un jeu de données avec des métadonnées complètes,  
**Afin de** le référencer dans le catalogue national.

**Tâches :**
- Modèle `Dataset` : titre, slug, description, mots_clés (array), licence, thématique, couverture_temporelle (début/fin), fréquence_mise_a_jour, organisation_id, statut (brouillon, en_attente, publié, archivé), created_at, updated_at
- Modèle `Theme` : Santé, Éducation, Économie, Transport, Environnement, etc. (seeds)
- Modèle `License` : Licence Ouverte Etalab 2.0 (inspirée), autres (seeds)
- Endpoints : `POST /datasets`, `GET /datasets/{slug}`, `PATCH /datasets/{slug}`
- Formulaire multi-étapes Next.js : `/producteur/jeux/nouveau`

**Champs obligatoires :**
- Titre, description (min. 100 caractères), organisation, licence, au moins 1 thématique, au moins 1 mot-clé

### US-3.2 — Ajout de ressources (fichiers)
**En tant qu'** producteur,  
**Je veux** uploader des fichiers de données,  
**Afin de** rendre les données téléchargeables.

**Tâches :**
- Modèle `Resource` : dataset_id, titre, description, format (CSV, JSON, XLSX, PDF, GeoJSON, XML), taille, url_stockage, checksum (SHA-256), type (fichier, url)
- Upload multipart vers MinIO/S3
- Formats acceptés : CSV, JSON, XLSX, PDF, GeoJSON, ZIP
- Limite de taille configurable (ex. 100 Mo par fichier, 500 Mo par dataset)
- Endpoint : `POST /datasets/{slug}/resources`

### US-3.3 — Référencement d'URL distantes
**En tant qu'** producteur,  
**Je veux** référencer une URL externe comme ressource,  
**Afin de** pointer vers des données hébergées ailleurs.

**Tâches :**
- Type ressource `url` : url, format déclaré, validation URL
- Vérification optionnelle de l'accessibilité (HEAD request)
- Endpoint : `POST /datasets/{slug}/resources` (type=url)

### US-3.4 — Espace producteur — liste des brouillons
**En tant qu'** producteur,  
**Je veux** voir mes jeux de données en cours,  
**Afin de** reprendre une publication interrompue.

**Tâches :**
- Page : `/producteur/jeux`
- Tableau : titre, organisation, statut, date modification, actions (éditer, supprimer)
- Filtres : statut, organisation (si membre de plusieurs)

### US-3.5 — Suppression et archivage
**En tant qu'** producteur ou admin,  
**Je veux** archiver un jeu de données,  
**Afin de** retirer des données obsolètes du catalogue public.

**Tâches :**
- Soft delete / statut `archivé`
- Les jeux archivés ne sont plus listés publiquement
- Admin peut restaurer

## Critères d'acceptation

- [ ] Un producteur peut créer un jeu de données en brouillon avec toutes les métadonnées P0
- [ ] Au moins un fichier CSV ou JSON peut être uploadé et associé au jeu
- [ ] Une URL distante peut être ajoutée comme ressource
- [ ] Le checksum SHA-256 est calculé à l'upload
- [ ] Seuls les membres de l'organisation peuvent créer/modifier des jeux pour cette org
- [ ] Les champs obligatoires sont validés côté API et front
- [ ] La liste `/producteur/jeux` affiche uniquement les jeux des orgs de l'utilisateur
- [ ] Upload > limite renvoie une erreur explicite
- [ ] Tests : upload fichier, création dataset, permissions

## Livrables

- Modèles Dataset, Resource, Theme, License
- API publication + upload S3
- Formulaire de création multi-étapes
- Espace producteur (liste brouillons)
- Seeds thématiques et licences

## Modèle de données (extrait)

```
Organization ──< Dataset ──< Resource
                    │
                    ├── Theme (M2M)
                    └── License (FK)
```
