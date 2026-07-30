# Sprint 2 — Gestion des organisations

## Informations générales

| Attribut | Valeur |
|----------|--------|
| **Durée** | 2 semaines |
| **Phase** | Phase 1 — MVP |
| **Priorité cahier des charges** | P0 |
| **Dépendances** | Sprint 1 (auth, RBAC) |

## Objectif du sprint

Permettre la création et la gestion des organisations productrices de données (administrations, ministères, agences), avec gestion des membres et pages publiques de présentation.

## User Stories

### US-2.1 — Création d'organisation
**En tant qu'** agent d'une administration,  
**Je veux** inscrire mon organisation sur la plateforme,  
**Afin de** publier des jeux de données au nom de mon entité.

**Tâches :**
- Modèle `Organization` : nom, slug, description, logo, site web, type (ministère, agence, collectivité, autre), statut (brouillon, active, suspendue)
- Endpoints : `POST /organizations`, `GET /organizations`, `GET /organizations/{slug}`
- Formulaire Next.js : `/organisations/nouvelle`
- Upload logo (MinIO/S3)
- Validation : nom unique, slug auto-généré

### US-2.2 — Gestion des membres
**En tant qu'** administrateur d'organisation,  
**Je veux** ajouter et retirer des membres avec des rôles,  
**Afin de** déléguer la publication de données.

**Tâches :**
- Modèle `OrganizationMember` : user_id, organization_id, role (`org_admin`, `contributor`, `reader`)
- Endpoints : `POST /organizations/{id}/members`, `DELETE /organizations/{id}/members/{user_id}`, `PATCH /organizations/{id}/members/{user_id}`
- Interface : `/organisations/{slug}/membres`
- Invitation par email (optionnel MVP : ajout direct par email existant)

| Rôle org | Publier | Modifier org | Gérer membres |
|----------|---------|--------------|---------------|
| org_admin | ✓ | ✓ | ✓ |
| contributor | ✓ | — | — |
| reader | — | — | — |

### US-2.3 — Page publique d'organisation
**En tant que** visiteur,  
**Je veux** consulter la page d'une organisation,  
**Afin de** découvrir qui produit les données et quels jeux sont disponibles.

**Tâches :**
- Page Next.js : `/organisations/{slug}`
- Affichage : logo, description, site web, liste des jeux de données (placeholder si Sprint 3 non terminé)
- Compteur de jeux de données publiés
- Design : carte asymétrique Ventriloc

### US-2.4 — Liste et recherche d'organisations
**En tant que** visiteur,  
**Je veux** parcourir toutes les organisations productrices,  
**Afin de** identifier les sources de données publiques.

**Tâches :**
- Page : `/organisations`
- Grille de cartes avec logo, nom, nombre de datasets
- Recherche par nom
- Filtre par type d'organisation

### US-2.5 — Modification et administration
**En tant qu'** admin plateforme ou org_admin,  
**Je veux** modifier ou suspendre une organisation,  
**Afin de** maintenir la qualité du catalogue.

**Tâches :**
- Endpoints : `PATCH /organizations/{id}`, `DELETE /organizations/{id}` (soft delete)
- Admin peut valider/activer une organisation nouvellement créée
- Historique des modifications (audit basique)

## Critères d'acceptation

- [ ] Un utilisateur authentifié peut créer une organisation avec les champs obligatoires
- [ ] L'org_admin peut ajouter un membre avec rôle contributor ou reader
- [ ] Un contributor ne peut pas modifier les paramètres de l'organisation
- [ ] La page publique `/organisations/{slug}` est accessible sans authentification
- [ ] Le logo s'affiche correctement (formats PNG, JPG, SVG)
- [ ] La liste `/organisations` affiche toutes les organisations actives avec pagination
- [ ] Un admin plateforme peut suspendre une organisation (ses datasets deviennent invisibles)
- [ ] Slug unique et URL-friendly (ex. `ministere-numerique`)

## Livrables

- API CRUD organisations + membres
- Pages : liste, détail, création, gestion membres
- Upload logo vers stockage S3
- Tests API et composants front

## Notes

La **certification** des organisations officielles (badge) est prévue en P2 — Sprint 11 ou ultérieur.
