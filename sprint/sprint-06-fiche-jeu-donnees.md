# Sprint 6 — Fiche jeu de données & téléchargement

## Informations générales

| Attribut | Valeur |
|----------|--------|
| **Durée** | 2 semaines |
| **Phase** | Phase 1 — MVP |
| **Priorité cahier des charges** | P0 |
| **Dépendances** | Sprint 5 (catalogue), Sprint 4 (métadonnées enrichies) |

## Objectif du sprint

Offrir une fiche détaillée pour chaque jeu de données avec métadonnées complètes, aperçu des données, téléchargement des ressources et comptabilisation des usages.

## User Stories

### US-6.1 — Fiche descriptive
**En tant que** visiteur,  
**Je veux** consulter toutes les informations d'un jeu de données,  
**Afin de** évaluer sa pertinence avant téléchargement.

**Tâches :**
- Page Next.js : `/donnees/{slug}`
- Sections : titre, description, producteur (lien org), licence, thématiques, couverture temporelle, fréquence MAJ, mots-clés, dates création/MAJ
- Fil d'Ariane : Accueil > Données > {titre}
- Meta tags SEO (Open Graph, Twitter Card)

### US-6.2 — Liste des ressources et téléchargement
**En tant que** réutilisateur,  
**Je veux** télécharger les fichiers de données,  
**Afin de** les exploiter dans mes analyses ou applications.

**Tâches :**
- Tableau des ressources : nom, format, taille, date, bouton télécharger
- Endpoint : `GET /datasets/{slug}/resources/{id}/download` (redirection signée S3 ou stream)
- Téléchargement sans authentification (open data)
- Compteur de téléchargements incrémenté à chaque download
- Support formats : CSV, JSON, XLSX, GeoJSON, PDF, ZIP

### US-6.3 — Aperçu des données
**En tant que** visiteur,  
**Je veux** prévisualiser les premières lignes,  
**Afin de** vérifier le contenu sans télécharger.

**Tâches :**
- Parsing des 10–50 premières lignes CSV/JSON côté API
- Endpoint : `GET /datasets/{slug}/resources/{id}/preview`
- Tableau HTML responsive dans la fiche
- Message explicite si format non prévisualisable (PDF, ZIP)

### US-6.4 — Métadonnées enrichies (affichage)
**En tant que** développeur,  
**Je veux** voir le schéma et le dictionnaire,  
**Afin de** intégrer les données correctement.

**Tâches :**
- Onglets ou sections : « Schéma », « Dictionnaire des données »
- Tableau colonne / type / description / exemple
- Lien vers endpoint API (préparation Sprint 13)

### US-6.5 — Compteur de vues
**En tant qu'** administrateur,  
**Je veux** tracker les consultations,  
**Afin de** mesurer l'intérêt pour les données.

**Tâches :**
- Incrément `view_count` à chaque visite de fiche (debounce par session/IP 24h)
- Affichage discret : « X vues · Y téléchargements »

### US-6.6 — Historique des versions (affichage P2)
**En tant que** réutilisateur,  
**Je veux** accéder aux versions antérieures,  
**Afin de** reproduire des analyses passées.

**Tâches (si Sprint 4 terminé) :**
- Section « Historique » listant les versions par ressource
- Téléchargement de versions spécifiques

## Critères d'acceptation

- [ ] La fiche `/donnees/{slug}` affiche toutes les métadonnées P0
- [ ] Le téléchargement d'un CSV fonctionne et incrémente le compteur
- [ ] L'aperçu CSV affiche au moins 10 lignes en moins de 2 s
- [ ] Les URLs de téléchargement expirent (signed URLs, 1 h) si stockage S3
- [ ] Un jeu non publié retourne HTTP 404 sur la fiche publique
- [ ] Le dictionnaire des données s'affiche si renseigné
- [ ] Les meta tags OG génèrent un aperçu correct au partage social
- [ ] Tests : download, preview CSV, compteurs

## Livrables

- Page fiche détail jeu de données
- Téléchargement sécurisé avec comptage
- Aperçu tabulaire CSV/JSON
- Affichage schéma et dictionnaire
- Tracking vues/téléchargements
