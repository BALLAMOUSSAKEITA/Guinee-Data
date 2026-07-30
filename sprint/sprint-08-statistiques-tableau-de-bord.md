# Sprint 8 — Statistiques & tableaux de bord

## Informations générales

| Attribut | Valeur |
|----------|--------|
| **Durée** | 2 semaines |
| **Phase** | Phase 1 — MVP (clôture) |
| **Priorité cahier des charges** | P0 / P1 |
| **Dépendances** | Sprints 5, 6, 7 (compteurs vues/téléchargements) |

## Objectif du sprint

Implémenter les statistiques globales de la plateforme, les statistiques par organisation et le tableau de bord personnel de l'utilisateur — visibilité sur l'impact de l'open data.

## User Stories

### US-8.1 — Statistiques globales (page publique)
**En tant que** visiteur ou décideur,  
**Je veux** voir les indicateurs clés de la plateforme,  
**Afin de** mesurer l'adoption de l'open data en Guinée.

**Tâches :**
- Page : `/statistiques` (publique)
- KPIs : nombre de jeux de données, organisations, réutilisations (0 si Sprint 9 non fait), téléchargements totaux, visiteurs (approximation)
- Graphiques : évolution publications par mois, top 10 jeux téléchargés, répartition par thématique
- Endpoint : `GET /stats/global`
- Agrégations SQL optimisées (materialized views optionnel)

### US-8.2 — Statistiques par organisation
**En tant qu'** org_admin,  
**Je veux** voir les performances de mon organisation,  
**Afin de** justifier et améliorer nos publications.

**Tâches :**
- Page : `/organisations/{slug}/statistiques` (org_admin + admin plateforme)
- Métriques : jeux publiés, vues totales, téléchargements, jeu le plus populaire
- Comparaison avec mois précédent (variation %)
- Endpoint : `GET /organizations/{slug}/stats`

### US-8.3 — Tableau de bord personnel
**En tant qu'** utilisateur connecté,  
**Je veux** suivre mes contributions,  
**Afin de** voir l'impact de mes publications.

**Tâches :**
- Section dans `/mon-compte` ou `/producteur`
- Mes jeux publiés avec vues/téléchargements
- Mes réutilisations soumises (si Sprint 9)
- Activité récente

### US-8.4 — Export des statistiques
**En tant qu'** administrateur,  
**Je veux** exporter les statistiques,  
**Afin de** produire des rapports officiels.

**Tâches :**
- Export CSV des stats globales et par organisation
- Endpoint : `GET /admin/stats/export?format=csv`
- Période configurable (mois, trimestre, année)

### US-8.5 — Sauvegarde automatique
**En tant qu'** administrateur système,  
**Je veux** des backups automatiques,  
**Afin de** garantir la continuité de service (P0 administration).

**Tâches :**
- Script backup PostgreSQL quotidien (pg_dump)
- Backup bucket MinIO/S3
- Rétention 30 jours
- Documentation procédure restauration
- Monitoring : alerte si backup échoue

## Critères d'acceptation

- [ ] La page `/statistiques` est accessible sans authentification
- [ ] Les compteurs globaux correspondent aux données réelles (± cache 5 min acceptable)
- [ ] L'org_admin voit uniquement les stats de ses organisations
- [ ] Les graphiques se chargent en < 3 s
- [ ] L'export CSV contient les métriques de la période sélectionnée
- [ ] Un backup quotidien est configuré et testé (restauration sur env dev)
- [ ] Les stats s'affichent correctement avec 0 réutilisation (avant Sprint 9)
- [ ] Design cohérent Ventriloc (graphiques Ember Orange / Graphite)

## Livrables

- Page statistiques publique
- Stats par organisation
- Tableau de bord personnel
- Export CSV admin
- Procédure backup/restauration
- Tests agrégations SQL

## Jalons MVP

**Fin Sprint 8 = MVP livrable** selon cahier des charges Phase 1 :
- Catalogue de données ✓
- Recherche ✓
- Téléchargement ✓
- Back-office de publication ✓
- Statistiques globales ✓
- Sauvegarde ✓

## KPIs MVP (objectifs internes sprint)

| Indicateur | Cible MVP |
|------------|-----------|
| Jeux de données publiés (seed + test) | ≥ 10 |
| Organisations actives | ≥ 3 |
| Uptime staging | ≥ 99 % |
| Temps recherche catalogue | < 500 ms |
