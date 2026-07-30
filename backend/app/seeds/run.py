"""Seed development data: roles, admin user, themes."""

import asyncio
import uuid

from passlib.context import CryptContext
from sqlalchemy import select

from app.database import async_session
from app.models import Role, Theme, User, UserRole

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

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

        admin = await session.scalar(select(User).where(User.email == ADMIN_EMAIL))
        if not admin:
            admin = User(
                id=uuid.uuid4(),
                email=ADMIN_EMAIL,
                password_hash=pwd_context.hash(ADMIN_PASSWORD),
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
