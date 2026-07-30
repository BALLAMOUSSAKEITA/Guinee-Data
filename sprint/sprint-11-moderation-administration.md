# Sprint 11 — Modération & administration

## Informations générales

| Attribut | Valeur |
|----------|--------|
| **Durée** | 2 semaines |
| **Phase** | Phase 2 — Communauté |
| **Priorité cahier des charges** | P1 / P2 |
| **Dépendances** | Sprint 10 (signalements), Sprint 7 (admin base) |

## Objectif du sprint

Renforcer les capacités d'administration : modération centralisée, certification des organisations, journal d'audit et configuration avancée de la plateforme.

## User Stories

### US-11.1 — Centre de modération
**En tant qu'** administrateur,  
**Je veux** un centre de modération unifié,  
**Afin de** traiter signalements, commentaires et contenus inappropriés.

**Tâches :**
- Page : `/admin/moderation`
- Onglets : Signalements ouverts, Commentaires signalés, Jeux en attente, Réutilisations en attente
- Actions : Résoudre, Rejeter, Masquer contenu, Contacter auteur
- Assignation optionnelle à un modérateur
- Endpoint : `PATCH /admin/reports/{id}`, `PATCH /admin/comments/{id}/moderate`

### US-11.2 — Certification des organisations (P2)
**En tant qu'** administrateur,  
**Je veux** certifier les organisations officielles,  
**Afin de** garantir l'authenticité des producteurs.

**Tâches :**
- Champ `certified` (boolean) + `certified_at` sur Organization
- Badge « Organisation certifiée » sur page org et cartes dataset
- Processus : demande certification → revue admin → approbation
- Endpoint : `POST /admin/organizations/{id}/certify`

### US-11.3 — Journal d'audit
**En tant qu'** administrateur,  
**Je veux** consulter un journal des actions sensibles,  
**Afin de** assurer la traçabilité (qui a fait quoi, quand).

**Tâches :**
- Modèle `AuditLog` : user_id, action, resource_type, resource_id, details (JSON), ip, created_at
- Événements tracés : login admin, validation dataset, suppression, changement rôle, modération
- Page : `/admin/audit` avec filtres (user, action, date)
- Rétention 1 an minimum
- Endpoint : `GET /admin/audit-logs`

### US-11.4 — Configuration plateforme avancée
**En tant qu'** administrateur,  
**Je veux** configurer les paramètres globaux,  
**Afin d'** adapter la plateforme sans redéploiement.

**Tâches :**
- Modèle `PlatformSetting` : clé/valeur (JSON)
- Paramètres : textes légaux, email support, limites upload, liste mots interdits, mode maintenance
- Page : `/admin/parametres`
- Cache settings avec invalidation

### US-11.5 — Gestion des rôles et permissions (affinage)
**En tant qu'** administrateur,  
**Je veux** une matrice de permissions claire,  
**Afin de** auditer les accès.

**Tâches :**
- Page admin : visualisation matrice rôles × permissions
- Permission granulaire : `moderate_comments`, `validate_datasets`, `manage_users`, etc.

## Critères d'acceptation

- [ ] Tous les signalements ouverts apparaissent dans le centre de modération
- [ ] Résoudre un signalement change son statut et notifie le rapporteur
- [ ] Les organisations certifiées affichent un badge visible
- [ ] Chaque action admin sensible génère une entrée audit log
- [ ] Les audit logs sont filtrables par date et utilisateur
- [ ] Le mode maintenance affiche une page dédiée aux visiteurs non-admin
- [ ] Seuls les admins accèdent à `/admin/*`
- [ ] Tests : modération, audit log, certification

## Livrables

- Centre de modération unifié
- Certification organisations
- Journal d'audit complet
- Configuration plateforme
- Badge organisation certifiée

## Fin Phase 2 — Communauté

À l'issue des Sprints 9–12 :
- Réutilisations et galerie ✓
- Commentaires et signalements ✓
- Modération et administration ✓
- Notifications (Sprint 12) ✓
