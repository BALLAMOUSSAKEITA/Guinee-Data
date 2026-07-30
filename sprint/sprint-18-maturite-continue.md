# Sprint 18 — Maturité & amélioration continue

## Informations générales

| Attribut | Valeur |
|----------|--------|
| **Durée** | Continu (cycles de 2 semaines) |
| **Phase** | Phase 4 — Maturité |
| **Priorité cahier des charges** | Continu |
| **Dépendances** | Toutes phases précédentes |

## Objectif

Ce sprint n'est pas un jalon unique mais un cadre pour l'amélioration continue post-lancement : performance, accessibilité, internationalisation, animation communautaire et évolutions majeures.

## Thématiques de backlog continu

### T-18.1 — Performance & scalabilité
- Migration recherche PostgreSQL → Elasticsearch si > 10 000 jeux
- CDN pour fichiers statiques et téléchargements populaires
- Cache Redis : catalogue, stats, pages accueil
- Optimisation requêtes N+1 SQLAlchemy
- Objectif : p95 API < 100 ms, LCP front < 2.5 s

### T-18.2 — Accessibilité (WCAG 2.1 AA)
- Audit accessibilité complet
- Navigation clavier sur catalogue et formulaires
- Contrastes Ventriloc validés (Graphite/White ratio ≥ 4.5:1)
- Screen reader : labels ARIA, live regions notifications
- Rapport audit public

### T-18.3 — Internationalisation (i18n)
- Français (langue principale) + Anglais (langue secondaire)
- next-intl ou équivalent
- Métadonnées datasets multilingues (optionnel)
- URLs : `/fr/donnees`, `/en/datasets`

### T-18.4 — SSO / OAuth gouvernemental
- Intégration SSO administration guinéenne (si disponible)
- OAuth 2.0 providers : Google (citoyens), compte gouvernemental
- Provisioning automatique comptes producteurs

### T-18.5 — Plateformes thématiques
- Sous-portails : `/sante`, `/education`, `/economie`
- Branding thématique (accent Brass ou dérivés)
- Filtres et contenus éditoriaux par thème
- KPIs par plateforme thématique

### T-18.6 — Qualité des données
- Score qualité dataset : métadonnées complètes, fichiers valides, MAJ récente
- Badge « Données de qualité »
- Rapports automatiques aux producteurs (données obsolètes > 1 an)
- Validation schema CSV/JSON à l'upload

### T-18.7 — Animation communauté
- Hackathons open data Guinée (landing pages événements)
- Newsletter mensuelle (intégration Mailchimp/Brevo)
- Blog `/actualites` — success stories réutilisations
- Programme ambassadeurs producteurs

### T-18.8 — Observabilité & SRE
- Monitoring : Prometheus + Grafana (ou Datadog)
- Alerting uptime (objectif 99,9 %)
- Logs centralisés (Loki ou ELK)
- Runbooks incidents documentés
- SLA public pour API

### T-18.9 — Sécurité avancée
- Pentest annuel
- Dependabot / audit CVE automatique
- WAF (Cloudflare ou équivalent)
- Chiffrement at-rest S3/PostgreSQL
- Conformité protection données personnelles

### T-18.10 — SDK & clients additionnels
- SDK JavaScript/TypeScript (`@dataguinee/client`)
- SDK R (communauté statistique)
- Plugin QGIS pour téléchargement direct
- Connecteur Google Sheets / Excel

## Critères d'acceptation (cadre sprint continu)

Chaque cycle de 2 semaines doit :
- [ ] Traiter ≥ 3 items du backlog priorisé (product owner)
- [ ] Maintenir uptime ≥ 99,9 %
- [ ] Ne pas régresser les tests E2E existants
- [ ] Documenter les changements (CHANGELOG)
- [ ] Mettre à jour les KPIs tableau de bord direction

## KPIs annuels (rappel cahier des charges)

| Indicateur | Cible 1 an | Mesure |
|------------|------------|--------|
| Jeux de données publiés | 200+ | `COUNT(datasets WHERE status=published)` |
| Organisations actives | 30+ | Orgs avec ≥ 1 publication / 6 mois |
| Téléchargements mensuels | 5 000+ | Analytics mois glissant |
| Réutilisations référencées | 50+ | `COUNT(reuses WHERE status=published)` |
| Visiteurs uniques mensuels | 20 000+ | Analytics anonymisé |
| Uptime | 99,9 % | Monitoring externe |
| Satisfaction utilisateurs | 85 %+ | Enquête semestrielle (NPS ou CSAT) |

## Processus d'amélioration continue

```
┌─────────────┐    ┌──────────────┐    ┌─────────────┐    ┌──────────┐
│  Métriques  │───▶│  Prioriser   │───▶│  Sprint 18  │───▶│  Mesurer │
│  & feedback │    │  backlog     │    │  (2 sem)    │    │  impact  │
└─────────────┘    └──────────────┘    └─────────────┘    └────┬─────┘
       ▲                                                        │
       └────────────────────────────────────────────────────────┘
```

## Revue trimestrielle recommandée

- Bilan KPIs vs cibles
- Retours producteurs (ateliers INS, ministères)
- Roadmap mise à jour
- Budget infrastructure réévalué
- Rapport au Comité de suivi (gouvernance cahier des charges §2.2)

## Ressources de référence

- [data.gouv.fr](https://www.data.gouv.fr/) — modèle fonctionnel
- [Licence Ouverte Etalab 2.0](https://www.etalab.gouv.fr/licence-ouverte-open-licence)
- Loi pour une République numérique (France, 2016) — inspiration cadre légal
