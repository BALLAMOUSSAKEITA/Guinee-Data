# Sprint 4 — Publication de données — Partie 2 (Versions & workflow)

## Informations générales

| Attribut | Valeur |
|----------|--------|
| **Durée** | 2 semaines |
| **Phase** | Phase 1 — MVP |
| **Priorité cahier des charges** | P1 |
| **Dépendances** | Sprint 3 |

## Objectif du sprint

Compléter le cycle de vie des jeux de données : gestion des versions, workflow de validation par un administrateur, et métadonnées enrichies (schéma, dictionnaire).

## User Stories

### US-4.1 — Gestion des versions
**En tant qu'** producteur,  
**Je veux** mettre à jour un fichier sans perdre l'historique,  
**Afin de** garantir la traçabilité des évolutions.

**Tâches :**
- Modèle `ResourceVersion` : resource_id, version_number, url_stockage, checksum, created_at, created_by, changelog
- Lors d'un remplacement de fichier : créer une nouvelle version, conserver les anciennes
- Endpoint : `POST /datasets/{slug}/resources/{id}/versions`
- Interface : historique des versions par ressource

### US-4.2 — Workflow de validation
**En tant qu'** administrateur,  
**Je veux** valider les jeux de données avant publication,  
**Afin de** garantir la qualité du catalogue.

**Tâches :**
- Statuts : `brouillon` → `en_attente` → `publié` / `rejeté`
- Producteur soumet : `POST /datasets/{slug}/submit`
- Admin valide ou rejette : `POST /admin/datasets/{slug}/approve`, `POST /admin/datasets/{slug}/reject` (avec motif)
- Notification email au producteur (acceptation/rejet)
- File d'attente admin : `/admin/validation`

### US-4.3 — Métadonnées enrichies
**En tant que** réutilisateur,  
**Je veux** consulter le schéma et le dictionnaire des données,  
**Afin de** comprendre la structure avant téléchargement.

**Tâches :**
- Champs JSON sur Dataset : `schema` (colonnes, types), `data_dictionary` (nom champ, description, type, exemple)
- Détection automatique du schéma CSV (première ligne + inférence types)
- Interface d'édition manuelle du dictionnaire dans le formulaire producteur
- Affichage en lecture seule sur la fiche publique (Sprint 6)

### US-4.4 — Planification de publication (P2 — optionnel)
**En tant qu'** producteur,  
**Je veux** programmer une date de publication,  
**Afin de** coordonner une communication officielle.

**Tâches (si capacité) :**
- Champ `published_at` (datetime future)
- Job Celery/APScheduler : publication automatique à la date prévue
- Sinon : reporter au Sprint 18

## Critères d'acceptation

- [ ] Remplacer un fichier crée une version N+1 ; la version N reste téléchargeable
- [ ] Un jeu `en_attente` n'apparaît pas dans le catalogue public
- [ ] L'admin peut approuver ou rejeter avec un commentaire obligatoire en cas de rejet
- [ ] Le producteur reçoit une notification après validation/rejet
- [ ] Le schéma CSV est auto-détecté pour les fichiers CSV uploadés
- [ ] Le dictionnaire des données est éditable et persisté en JSON
- [ ] L'historique des versions est consultable dans le back-office producteur
- [ ] Tests : workflow complet brouillon → soumis → publié

## Livrables

- Système de versioning des ressources
- Workflow validation admin
- Métadonnées enrichies (schéma + dictionnaire)
- File d'attente validation admin
- Tests workflow publication

## Diagramme de workflow

```
┌──────────┐    submit    ┌─────────────┐   approve   ┌─────────┐
│ brouillon│─────────────▶│ en_attente  │────────────▶│ publié  │
└──────────┘              └──────┬──────┘             └─────────┘
                                 │ reject
                                 ▼
                          ┌──────────┐
                          │ rejeté   │──▶ retour brouillon
                          └──────────┘
```
