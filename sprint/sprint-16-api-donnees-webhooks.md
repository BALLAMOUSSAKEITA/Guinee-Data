# Sprint 16 — API de données & webhooks

## Informations générales

| Attribut | Valeur |
|----------|--------|
| **Durée** | 2 semaines |
| **Phase** | Phase 3 — API & Interopérabilité (clôture) |
| **Priorité cahier des charges** | P2 / P3 |
| **Dépendances** | Sprint 13 (API REST), Sprint 12 (notifications) |

## Objectif du sprint

Exposer des endpoints de données dynamiques pour certains jeux (API-first datasets) et implémenter les webhooks pour notifier les réutilisateurs des mises à jour.

## User Stories

### US-16.1 — Jeux de données « API-first »
**En tant qu'** intégrateur,  
**Je veux** interroger certaines données via API REST,  
**Afin de** obtenir des données à jour sans télécharger de fichiers.

**Tâches :**
- Type ressource `api` : URL endpoint interne ou externe proxy
- Endpoint proxy : `GET /api/v1/datasets/{slug}/data` — retourne JSON paginé
- Cas d'usage initial : annuaire organisations, liste thématiques, métadonnées catalogue
- Pour données tabulaires stockées : endpoint query avec filtres basiques (`?column=value`)
- Documentation par jeu : onglet « API » sur fiche dataset

### US-16.2 — Webhooks
**En tant qu'** développeur d'une application tierce,  
**Je veux** recevoir des notifications HTTP lors de mises à jour,  
**Afin de** synchroniser automatiquement mes données.

**Tâches :**
- Modèle `Webhook` : user_id, url, secret, events (dataset.published, dataset.updated, resource.updated), active
- Modèle `WebhookDelivery` : webhook_id, event, payload, status, response_code, attempts
- Endpoints : CRUD `/api/v1/webhooks`
- UI : `/mon-compte/webhooks`
- Worker async : envoi POST avec signature HMAC-SHA256 (`X-DataGuinee-Signature`)
- Retry : 3 tentatives, backoff exponentiel
- Payload JSON : event, timestamp, data (dataset summary)

### US-16.3 — Événements webhook
**En tant qu'** système,  
**Je veux** déclencher les webhooks aux bons moments.

**Tâches :**
- `dataset.published` — nouveau jeu publié
- `dataset.updated` — métadonnées modifiées
- `resource.updated` — nouvelle version ressource
- Log deliveries + interface admin debug

### US-16.4 — Sécurité webhooks
**En tant qu'** développeur,  
**Je veux** vérifier l'authenticité des webhooks,  
**Afin de** éviter les requêtes frauduleuses.

**Tâches :**
- Secret généré à la création (affiché une fois)
- Documentation vérification signature
- Validation URL webhook (HTTPS obligatoire en prod)
- Timeout delivery 10s

## Critères d'acceptation

- [ ] `GET /api/v1/datasets/{slug}/data` retourne des données JSON paginées pour les jeux API-first
- [ ] Un utilisateur peut créer un webhook avec URL HTTPS et sélectionner les événements
- [ ] La publication d'un dataset déclenche les webhooks abonnés en < 60 s
- [ ] La signature HMAC est vérifiable côté client (doc + exemple Python)
- [ ] Les deliveries échouées sont retentées 3 fois
- [ ] L'historique des deliveries est consultable par le propriétaire du webhook
- [ ] HTTP non-HTTPS rejeté en production
- [ ] Tests : webhook delivery, signature, retry

## Livrables

- Endpoints API de données (proxy + query)
- Système webhooks complet
- UI gestion webhooks
- Documentation sécurité webhooks
- Worker async deliveries

## Fin Phase 3 — API & Interop

À l'issue des Sprints 13–16 :
- API REST publique ✓
- Documentation et exports ✓
- SDK Python ✓
- API de données et webhooks ✓

## Note P3

Les webhooks sont classés P3 dans le cahier des charges ; leur implémentation en Sprint 16 est recommandée pour l'écosystème développeur mais peut être reportée si contraintes de délai.
