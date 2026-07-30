# Sprint 5 — Catalogue public & recherche

## Informations générales

| Attribut | Valeur |
|----------|--------|
| **Durée** | 2 semaines |
| **Phase** | Phase 1 — MVP |
| **Priorité cahier des charges** | P0 |
| **Dépendances** | Sprint 4 (jeux publiés disponibles) |

## Objectif du sprint

Mettre à disposition le catalogue public de jeux de données avec recherche plein texte, filtres avancés, facettes thématiques et tri — cœur de l'expérience citoyenne.

## User Stories

### US-5.1 — Page catalogue
**En tant que** visiteur,  
**Je veux** parcourir tous les jeux de données publiés,  
**Afin de** découvrir les données publiques disponibles.

**Tâches :**
- Page Next.js : `/donnees` (catalogue)
- Grille de cartes asymétriques Ventriloc par jeu de données
- Carte : titre, organisation, thématique(s), format(s), date MAJ, badge licence
- Pagination (20 résultats par page)
- Endpoint : `GET /datasets?status=published&page=&limit=`

### US-5.2 — Recherche plein texte
**En tant que** visiteur,  
**Je veux** rechercher par mots-clés,  
**Afin de** trouver rapidement un jeu de données pertinent.

**Tâches :**
- Index PostgreSQL full-text (tsvector) sur titre, description, mots_clés
- Endpoint : `GET /datasets?q=`
- Barre de recherche persistante (header + hero page accueil)
- Highlight des termes trouvés (optionnel)
- Recherche avec debounce côté front (300 ms)

### US-5.3 — Filtres avancés
**En tant que** chercheur,  
**Je veux** filtrer par organisation, thématique, format et date,  
**Afin de** affiner mes résultats.

**Tâches :**
- Filtres : organisation (select), thématique (facettes), format (CSV, JSON, etc.), date MAJ (dernière semaine, mois, année)
- Combinaison filtres + recherche textuelle
- Compteur de résultats par facette
- URL query params pour partage (`/donnees?q=santé&theme=sante&format=csv`)

### US-5.4 — Facettes thématiques
**En tant que** visiteur,  
**Je veux** naviguer par catégories (Santé, Éducation, Économie…),  
**Afin d'** explorer les données par domaine.

**Tâches :**
- Sidebar ou chips de facettes cliquables
- Compteur par thématique
- Page thématique : `/donnees/thematiques/{slug}`

### US-5.5 — Tri des résultats
**En tant que** visiteur,  
**Je veux** trier les résultats,  
**Afin de** prioriser selon mes besoins.

**Tâches :**
- Tri P0 : pertinence (score full-text), date de mise à jour (récent)
- Tri P1 : popularité (téléchargements), nombre de vues
- Select de tri dans l'interface
- Endpoint : `sort=relevance|updated_at|downloads|views`

### US-5.6 — Page d'accueil
**En tant que** visiteur,  
**Je veux** une page d'accueil engageante,  
**Afin de** comprendre la mission de Data Guinée.

**Tâches :**
- Hero avec titre display, barre de recherche centrale
- Compteurs : jeux de données, organisations, téléchargements (données réelles)
- Data cards dashboard (derniers jeux publiés, thématiques populaires)
- Design conforme maquettes cahier des charges (section 5.2)

## Critères d'acceptation

- [ ] Seuls les jeux au statut `publié` apparaissent dans le catalogue
- [ ] La recherche « santé » retourne les jeux contenant le terme dans titre/description/mots-clés
- [ ] Les filtres sont combinables et reflétés dans l'URL
- [ ] Les facettes affichent le nombre correct de jeux par thématique
- [ ] Le tri par date affiche les jeux les plus récemment mis à jour en premier
- [ ] La pagination fonctionne au-delà de 20 résultats
- [ ] La page d'accueil affiche les compteurs en temps réel
- [ ] Performance : recherche < 500 ms pour 1000 jeux
- [ ] Responsive mobile et desktop
- [ ] Accessibilité : navigation clavier, labels ARIA sur filtres

## Livrables

- Page catalogue `/donnees` avec recherche et filtres
- Page d'accueil avec hero et compteurs
- Index full-text PostgreSQL
- Pages thématiques
- Tests recherche et filtres

## Notes techniques

Elasticsearch peut remplacer PostgreSQL full-text en Phase 3 si les volumes le justifient (> 10 000 jeux).
