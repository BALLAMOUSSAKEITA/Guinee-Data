# Sprint 12 — Notifications & abonnements

## Informations générales

| Attribut | Valeur |
|----------|--------|
| **Durée** | 2 semaines |
| **Phase** | Phase 2 — Communauté (clôture) |
| **Priorité cahier des charges** | P2 |
| **Dépendances** | Sprint 4 (publications), Sprint 10 (commentaires), Sprint 1 (auth) |

## Objectif du sprint

Permettre aux utilisateurs de s'abonner aux mises à jour de jeux de données ou d'organisations et recevoir des notifications — engagement communautaire et rétention.

## User Stories

### US-12.1 — Abonnement à un jeu de données
**En tant qu'** utilisateur connecté,  
**Je veux** m'abonner aux mises à jour d'un jeu,  
**Afin d'** être informé des nouvelles versions.

**Tâches :**
- Modèle `Subscription` : user_id, target_type (dataset, organization), target_id, created_at
- Bouton « S'abonner » sur fiche dataset
- Endpoints : `POST /subscriptions`, `DELETE /subscriptions/{id}`, `GET /users/me/subscriptions`
- Page : `/mon-compte/abonnements`

### US-12.2 — Abonnement à une organisation
**En tant qu'** utilisateur,  
**Je veux** suivre une organisation,  
**Afin d'** être alerté de ses nouvelles publications.

**Tâches :**
- Même modèle Subscription avec `target_type=organization`
- Bouton sur page organisation

### US-12.3 — Notifications in-app
**En tant qu'** utilisateur,  
**Je veux** voir mes notifications dans la plateforme,  
**Afin de** rester informé sans email.

**Tâches :**
- Modèle `Notification` : user_id, type, title, message, link, read (boolean), created_at
- Types : dataset_updated, dataset_published, new_comment, report_resolved, organization_new_dataset
- Icône cloche dans header avec badge non-lus
- Page : `/mon-compte/notifications`
- Endpoints : `GET /notifications`, `PATCH /notifications/{id}/read`, `POST /notifications/read-all`

### US-12.4 — Notifications email
**En tant qu'** utilisateur,  
**Je veux** recevoir des emails pour les événements importants,  
**Afin de** ne pas manquer les mises à jour.

**Tâches :**
- Service email (SMTP ou SendGrid/Mailgun)
- Templates HTML Ventriloc : nouvelle version dataset, nouveau jeu org suivie, réponse à commentaire
- Préférences utilisateur : activer/désactiver par type
- Job async (Celery ou BackgroundTasks FastAPI) pour envoi

### US-12.5 — Déclencheurs de notifications
**En tant qu'** système,  
**Je veux** créer des notifications aux bons moments,  
**Afin de** informer les abonnés automatiquement.

**Tâches :**
- Hook publication dataset → notifier abonnés org + abonnés dataset
- Hook nouvelle version ressource → notifier abonnés dataset
- Hook réponse commentaire → notifier auteur commentaire parent
- Hook résolution signalement → notifier rapporteur

## Critères d'acceptation

- [ ] Un utilisateur peut s'abonner/se désabonner en un clic
- [ ] La publication d'un nouveau jeu notifie les abonnés de l'organisation
- [ ] Une mise à jour de jeu notifie les abonnés du jeu
- [ ] Les notifications in-app apparaissent avec badge compteur
- [ ] L'utilisateur peut marquer toutes les notifications comme lues
- [ ] Les emails respectent les préférences utilisateur
- [ ] Pas de notification si l'utilisateur est l'auteur de l'action
- [ ] Tests : abonnements, déclencheurs, préférences email

## Livrables

- Système d'abonnements (dataset + org)
- Notifications in-app + email
- Préférences notifications utilisateur
- Templates email Ventriloc
- Jobs async envoi notifications

## Notes

OAuth 2.0 / SSO peut être ajouté en parallèle si partenariat gouvernemental (hors scope sprint, prérequis infrastructure).
