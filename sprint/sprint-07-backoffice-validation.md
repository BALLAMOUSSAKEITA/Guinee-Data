# Sprint 7 — Back-office producteur & validation

## Informations générales

| Attribut | Valeur |
|----------|--------|
| **Durée** | 2 semaines |
| **Phase** | Phase 1 — MVP |
| **Priorité cahier des charges** | P1 |
| **Dépendances** | Sprints 3, 4, 6 |

## Objectif du sprint

Consolider l'espace producteur avec un tableau de bord complet, améliorer le workflow de validation admin et finaliser les fonctionnalités de gestion du cycle de vie des jeux de données.

## User Stories

### US-7.1 — Tableau de bord producteur
**En tant qu'** agent producteur,  
**Je veux** un tableau de bord centralisé,  
**Afin de** suivre l'état de mes publications.

**Tâches :**
- Page : `/producteur`
- Widgets : jeux publiés, en attente, brouillons, total téléchargements, total vues
- Graphique simple : téléchargements sur 30 jours (par jeu ou global)
- Actions rapides : « Publier un jeu », « Voir les brouillons »
- Liste des derniers jeux modifiés

### US-7.2 — Édition complète d'un jeu
**En tant qu'** producteur,  
**Je veux** modifier un jeu existant,  
**Afin de** corriger ou enrichir les métadonnées.

**Tâches :**
- Page : `/producteur/jeux/{slug}/editer`
- Réutilisation du formulaire création en mode édition
- Gestion des ressources : ajouter, remplacer (nouvelle version), supprimer
- Historique des modifications (qui, quand, quoi — audit basique)

### US-7.3 — Interface admin validation
**En tant qu'** administrateur,  
**Je veux** une interface dédiée à la validation,  
**Afin de** traiter efficacement les soumissions.

**Tâches :**
- Page : `/admin/validation`
- Liste des jeux `en_attente` triés par date de soumission
- Vue détail avec prévisualisation des métadonnées et ressources
- Actions : Approuver, Rejeter (modal avec motif), Demander modifications
- Filtres : organisation, thématique, date soumission

### US-7.4 — Interface admin — configuration
**En tant qu'** administrateur,  
**Je veux** gérer les thématiques et licences,  
**Afin d'** adapter le catalogue aux besoins nationaux.

**Tâches :**
- CRUD thématiques : `/admin/thematiques`
- CRUD licences : `/admin/licences`
- Paramètres plateforme : nom, logo, texte accueil, contact support

### US-7.5 — Gestion des membres org (amélioration)
**En tant qu'** org_admin,  
**Je veux** une interface intuitive pour gérer mon équipe,  
**Afin de** déléguer efficacement.

**Tâches :**
- Amélioration UX page membres (Sprint 2)
- Transfert du rôle org_admin
- Journal des actions membres (qui a publié quoi)

## Critères d'acceptation

- [ ] Le tableau de bord producteur affiche des statistiques exactes
- [ ] Un producteur peut éditer un brouillon et resoumettre après rejet
- [ ] L'admin voit tous les jeux en attente avec délai depuis soumission
- [ ] Le rejet sans motif est impossible
- [ ] Les thématiques CRUDées apparaissent immédiatement dans les filtres catalogue
- [ ] Seul un org_admin ou admin plateforme peut modifier les paramètres org
- [ ] Le graphique téléchargements affiche des données sur 30 jours
- [ ] Tests E2E : parcours complet producteur → validation → publication

## Livrables

- Tableau de bord producteur
- Interface admin validation et configuration
- Édition complète des jeux
- Audit basique des modifications
- Tests E2E workflow publication

## Fin de Phase 1 — MVP

À l'issue de ce sprint (+ Sprint 8), la plateforme MVP est utilisable :
- Catalogue consultable et searchable
- Téléchargement des données
- Publication par les organisations avec validation admin
