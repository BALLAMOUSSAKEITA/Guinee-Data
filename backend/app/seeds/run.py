"""Seed development data: roles, admin user, themes."""

import asyncio
import uuid

from sqlalchemy import select

from app.core.security import hash_password
from app.database import async_session
from app.models import License, Role, Theme, User, UserRole

ROLES = [
    ("admin", "Administrateur plateforme"),
    ("producteur", "Producteur de données"),
    ("utilisateur", "Utilisateur standard"),
]

THEMES = [
    ("Santé", "sante", "Données relatives à la santé publique"),
    ("Éducation", "education", "Données du secteur éducatif"),
    ("Économie", "economie", "Indicateurs économiques et financiers"),
    ("Transport", "transport", "Infrastructures et mobilité"),
    ("Environnement", "environnement", "Données environnementales et climatiques"),
    ("Agriculture", "agriculture", "Secteur agricole et rural"),
    ("Gouvernance", "gouvernance", "Transparence et administration publique"),
]

LICENSES = [
    (
        "Licence Ouverte Etalab 2.0",
        "etalab-2.0",
        "https://www.etalab.gouv.fr/licence-ouverte-open-licence",
        "Licence ouverte du gouvernement français, adaptée pour la Guinée",
    ),
    (
        "Creative Commons BY 4.0",
        "cc-by-4.0",
        "https://creativecommons.org/licenses/by/4.0/",
        "Attribution internationale 4.0",
    ),
    (
        "Creative Commons BY-SA 4.0",
        "cc-by-sa-4.0",
        "https://creativecommons.org/licenses/by-sa/4.0/",
        "Attribution — Partage dans les mêmes conditions 4.0",
    ),
    (
        "Domaine public",
        "public-domain",
        None,
        "Données librement réutilisables sans restriction",
    ),
]

ADMIN_EMAIL = "admin@data.gouv.gn"
ADMIN_PASSWORD = "admin123!"


async def seed() -> None:
    async with async_session() as session:
        for name, description in ROLES:
            exists = await session.scalar(select(Role).where(Role.name == name))
            if not exists:
                session.add(Role(name=name, description=description))

        for name, slug, description in THEMES:
            exists = await session.scalar(select(Theme).where(Theme.slug == slug))
            if not exists:
                session.add(Theme(name=name, slug=slug, description=description))

        for name, slug, url, description in LICENSES:
            exists = await session.scalar(select(License).where(License.slug == slug))
            if not exists:
                session.add(License(name=name, slug=slug, url=url, description=description))

        admin = await session.scalar(select(User).where(User.email == ADMIN_EMAIL))
        if not admin:
            admin = User(
                id=uuid.uuid4(),
                email=ADMIN_EMAIL,
                password_hash=hash_password(ADMIN_PASSWORD),
                first_name="Admin",
                last_name="Data Guinée",
                is_active=True,
            )
            session.add(admin)
            await session.flush()

            admin_role = await session.scalar(select(Role).where(Role.name == "admin"))
            if admin_role:
                session.add(UserRole(user_id=admin.id, role_id=admin_role.id))

        await session.commit()
        print("Seed terminé avec succès.")
        print(f"  Admin : {ADMIN_EMAIL} / {ADMIN_PASSWORD}")


if __name__ == "__main__":
    asyncio.run(seed())
