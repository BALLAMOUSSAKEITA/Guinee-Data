from enum import StrEnum


class RoleName(StrEnum):
    ADMIN = "admin"
    PRODUCTEUR = "producteur"
    UTILISATEUR = "utilisateur"


ROLE_PERMISSIONS: dict[RoleName, set[str]] = {
    RoleName.UTILISATEUR: {
        "catalogue:read",
        "moderation:report",
    },
    RoleName.PRODUCTEUR: {
        "catalogue:read",
        "publication:crud_org",
        "moderation:report",
    },
    RoleName.ADMIN: {
        "catalogue:read",
        "publication:crud_all",
        "admin:crud",
        "moderation:manage",
        "moderate_comments",
        "validate_datasets",
        "manage_users",
    },
}


def role_has_permission(role: RoleName, permission: str) -> bool:
    return permission in ROLE_PERMISSIONS.get(role, set())
