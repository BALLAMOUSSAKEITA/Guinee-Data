# RBAC — Rôles et permissions

Data Guinée utilise un contrôle d'accès basé sur les rôles (RBAC) avec trois rôles principaux.

## Rôles

| Rôle | Description |
|------|-------------|
| `utilisateur` | Citoyen ou agent public — accès en lecture au catalogue |
| `producteur` | Producteur de données au sein d'une organisation |
| `admin` | Administrateur plateforme — accès complet |

## Matrice des permissions

| Permission | utilisateur | producteur | admin |
|------------|:-----------:|:----------:|:-----:|
| `catalogue:read` | ✓ | ✓ | ✓ |
| `publication:crud_org` | — | ✓ | ✓ |
| `publication:crud_all` | — | — | ✓ |
| `admin:crud` | — | — | ✓ |
| `moderation:report` | ✓ | ✓ | ✓ |
| `moderation:manage` | — | — | ✓ |

## Attribution des rôles

- **Inscription** : le rôle `utilisateur` est attribué automatiquement.
- **Administration** : seuls les utilisateurs avec le rôle `admin` peuvent modifier les rôles via `PATCH /admin/users/{id}`.

## Vérification côté API

Les dépendances FastAPI dans `app/core/deps.py` protègent les endpoints :

- `CurrentUser` — utilisateur authentifié (JWT Bearer valide)
- `RequireAdmin` — utilisateur avec le rôle `admin`

```python
from app.core.deps import RequireAdmin

@router.get("/admin/users")
async def list_users(_: RequireAdmin):
    ...
```

## JWT

Les tokens d'accès incluent le claim `roles` pour faciliter la validation côté client, mais la source de vérité reste la base de données vérifiée à chaque requête authentifiée.

## Refresh tokens

Les refresh tokens sont stockés hashés (SHA-256) en base. Chaque rotation (`POST /auth/refresh`) révoque l'ancien token et en émet un nouveau.
