# Sprint 1 — Authentification & Gestion des utilisateurs

## Informations générales

| Attribut | Valeur |
|----------|--------|
| **Durée** | 2 semaines |
| **Phase** | Phase 1 — MVP |
| **Priorité cahier des charges** | P0 |
| **Dépendances** | Sprint 0 |

## Objectif du sprint

Implémenter l'authentification sécurisée (JWT), la gestion des utilisateurs (CRUD) et le système de rôles RBAC (admin, producteur, utilisateur) conformément aux exigences de sécurité du cahier des charges.

## User Stories

### US-1.1 — Inscription et connexion
**En tant que** citoyen ou agent public,  
**Je veux** créer un compte et me connecter,  
**Afin d'** accéder aux fonctionnalités personnalisées de la plateforme.

**Tâches :**
- Modèle `User` : email, mot de passe hashé (bcrypt/argon2), nom, prénom, statut, dates
- Endpoints : `POST /auth/register`, `POST /auth/login`, `POST /auth/refresh`, `POST /auth/logout`
- Émission JWT (access token + refresh token)
- Pages Next.js : `/connexion`, `/inscription`
- Validation des formulaires (email valide, mot de passe fort)

### US-1.2 — Gestion des rôles (RBAC)
**En tant qu'** administrateur,  
**Je veux** attribuer des rôles aux utilisateurs,  
**Afin de** contrôler les permissions sur la plateforme.

**Tâches :**
- Modèle `Role` : `admin`, `producteur`, `utilisateur` (lecteur)
- Table de liaison `user_roles`
- Middleware FastAPI de vérification des permissions
- Décorateurs/guards : `@require_role("admin")`
- Matrice de permissions documentée

| Rôle | Catalogue | Publication | Admin | Modération |
|------|-----------|-------------|-------|------------|
| utilisateur | Lecture | — | — | Signalement |
| producteur | Lecture | CRUD (org) | — | Signalement |
| admin | Lecture | CRUD (tout) | CRUD | Modération |

### US-1.3 — Profil utilisateur
**En tant qu'** utilisateur connecté,  
**Je veux** consulter et modifier mon profil,  
**Afin de** maintenir mes informations à jour.

**Tâches :**
- Endpoints : `GET /users/me`, `PATCH /users/me`, `POST /users/me/password`
- Page Next.js : `/mon-compte`
- Gestion de session côté Next.js (cookies httpOnly ou stockage sécurisé)

### US-1.4 — Administration des utilisateurs (CRUD)
**En tant qu'** administrateur,  
**Je veux** lister, créer, modifier et désactiver des utilisateurs,  
**Afin de** gérer les accès à la plateforme.

**Tâches :**
- Endpoints admin : `GET /admin/users`, `POST /admin/users`, `PATCH /admin/users/{id}`, `DELETE /admin/users/{id}` (soft delete)
- Interface back-office : `/admin/utilisateurs`
- Recherche et pagination des utilisateurs
- Attribution/modification des rôles

### US-1.5 — Sécurité
**En tant qu'** équipe technique,  
**Je veux** des mesures de sécurité conformes au cahier des charges,  
**Afin de** protéger les données sensibles.

**Tâches :**
- Rate limiting sur `/auth/login` (ex. 5 tentatives / 15 min)
- Protection CSRF sur les formulaires
- Headers de sécurité (CSP, HSTS)
- Validation et sanitisation des entrées (Pydantic)
- Logs des tentatives de connexion échouées

## Critères d'acceptation

- [ ] Un utilisateur peut s'inscrire avec email/mot de passe et recevoir un JWT valide
- [ ] Un utilisateur peut se connecter et accéder à `/mon-compte`
- [ ] Les tokens expirés sont rejetés avec HTTP 401
- [ ] Un utilisateur sans rôle `admin` ne peut pas accéder à `/admin/*`
- [ ] L'admin peut CRUD les utilisateurs et modifier leurs rôles
- [ ] Les mots de passe ne sont jamais stockés en clair
- [ ] Le rate limiting bloque les tentatives de brute force
- [ ] Les pages auth respectent le design system Ventriloc
- [ ] Tests : couverture ≥ 80 % sur le module auth

## Livrables

- Module auth FastAPI complet (JWT + RBAC)
- Pages connexion, inscription, mon compte
- Interface admin utilisateurs
- Documentation des rôles et permissions
- Tests unitaires et d'intégration auth

## Définition of Done

- Code revu et mergé
- Tests passants en CI
- Swagger documenté pour tous les endpoints auth
- Aucune vulnérabilité OWASP Top 10 identifiée sur l'auth
