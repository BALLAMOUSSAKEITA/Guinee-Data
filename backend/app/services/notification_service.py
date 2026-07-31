import logging
import uuid

from fastapi import BackgroundTasks, HTTPException
from sqlalchemy import func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Notification, NotificationPreference, User
from app.schemas.notification import NOTIFICATION_TYPES, NotificationType
from app.services.email_service import send_email
from app.services.email_templates import (
    template_dataset_approved,
    template_dataset_published,
    template_dataset_rejected,
    template_dataset_updated,
    template_new_comment,
    template_report_resolved,
)
from app.config import settings

from app.services.subscription_service import get_subscriber_user_ids

logger = logging.getLogger(__name__)

DEFAULT_PREFS = {
    t: {"in_app": True, "email": True}
    for t in NOTIFICATION_TYPES
}


async def get_preferences(db: AsyncSession, user_id: uuid.UUID) -> dict:
    row = await db.get(NotificationPreference, user_id)
    if row is None:
        return dict(DEFAULT_PREFS)
    merged = dict(DEFAULT_PREFS)
    if isinstance(row.preferences, dict):
        merged.update(row.preferences)
    return merged


async def update_preferences(db: AsyncSession, user_id: uuid.UUID, prefs: dict) -> dict:
    row = await db.get(NotificationPreference, user_id)
    if row is None:
        row = NotificationPreference(user_id=user_id, preferences=prefs)
        db.add(row)
    else:
        merged = dict(row.preferences or {})
        merged.update(prefs)
        row.preferences = merged
    await db.commit()
    return await get_preferences(db, user_id)


def _pref_enabled(prefs: dict, ntype: str, channel: str) -> bool:
    type_prefs = prefs.get(ntype, {})
    return bool(type_prefs.get(channel, True))


async def create_notification(
    db: AsyncSession,
    user_id: uuid.UUID,
    notification_type: str,
    title: str,
    message: str,
    link: str | None = None,
    actor_id: uuid.UUID | None = None,
    background_tasks: BackgroundTasks | None = None,
    email_subject: str | None = None,
    email_html: str | None = None,
) -> Notification | None:
    if actor_id and actor_id == user_id:
        return None

    prefs = await get_preferences(db, user_id)
    in_app = _pref_enabled(prefs, notification_type, "in_app")
    email_on = _pref_enabled(prefs, notification_type, "email")

    notification = None
    if in_app:
        notification = Notification(
            user_id=user_id,
            notification_type=notification_type,
            title=title,
            message=message,
            link=link,
            read=False,
        )
        db.add(notification)

    if email_on and email_subject and email_html and background_tasks:
        user = await db.get(User, user_id)
        if user:
            background_tasks.add_task(send_email, user.email, email_subject, email_html)

    if notification:
        await db.flush()
    return notification


async def list_notifications(
    db: AsyncSession, user: User, page: int = 1, page_size: int = 20
) -> dict:
    base = Notification.user_id == user.id
    total = int(await db.scalar(select(func.count(Notification.id)).where(base)) or 0)
    unread = int(
        await db.scalar(
            select(func.count(Notification.id)).where(base, Notification.read.is_(False))
        )
        or 0
    )
    result = await db.execute(
        select(Notification)
        .where(base)
        .order_by(Notification.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    items = list(result.scalars().all())
    return {
        "items": items,
        "total": total,
        "unread_count": unread,
        "page": page,
        "page_size": page_size,
    }


async def unread_count(db: AsyncSession, user_id: uuid.UUID) -> int:
    return int(
        await db.scalar(
            select(func.count(Notification.id)).where(
                Notification.user_id == user_id,
                Notification.read.is_(False),
            )
        )
        or 0
    )


async def mark_read(db: AsyncSession, user: User, notification_id: uuid.UUID) -> None:
    notif = await db.scalar(
        select(Notification).where(
            Notification.id == notification_id,
            Notification.user_id == user.id,
        )
    )
    if notif is None:
        raise HTTPException(status_code=404, detail="Notification introuvable")
    notif.read = True
    await db.commit()


async def mark_all_read(db: AsyncSession, user: User) -> None:
    await db.execute(
        update(Notification)
        .where(Notification.user_id == user.id, Notification.read.is_(False))
        .values(read=True)
    )
    await db.commit()


async def notify_dataset_published_to_subscribers(
    db: AsyncSession,
    dataset,
    background_tasks: BackgroundTasks | None = None,
    actor_id: uuid.UUID | None = None,
) -> None:
    frontend_base = settings.frontend_url
    link = f"{frontend_base}/donnees/{dataset.slug}"

    org_subs = await get_subscriber_user_ids(
        db, "organization", dataset.organization_id, exclude_user_id=actor_id
    )
    for uid in org_subs:
        await create_notification(
            db,
            uid,
            NotificationType.ORGANIZATION_NEW_DATASET.value,
            "Nouveau jeu publié",
            f"{dataset.title} est disponible sur la plateforme.",
            link,
            actor_id,
            background_tasks,
            f"Nouveau jeu — {dataset.title}",
            template_dataset_published(dataset.title, link),
        )

    ds_subs = await get_subscriber_user_ids(
        db, "dataset", dataset.id, exclude_user_id=actor_id
    )
    for uid in ds_subs:
        await create_notification(
            db,
            uid,
            NotificationType.DATASET_PUBLISHED.value,
            "Jeu publié",
            f"Le jeu {dataset.title} que vous suivez est publié.",
            link,
            actor_id,
            background_tasks,
            f"Jeu publié — {dataset.title}",
            template_dataset_published(dataset.title, link),
        )
    await db.commit()


async def notify_dataset_updated(
    db: AsyncSession,
    dataset,
    background_tasks: BackgroundTasks | None = None,
    actor_id: uuid.UUID | None = None,
) -> None:
    link = f"{settings.frontend_url}/donnees/{dataset.slug}"
    subs = await get_subscriber_user_ids(db, "dataset", dataset.id, exclude_user_id=actor_id)
    for uid in subs:
        await create_notification(
            db,
            uid,
            NotificationType.DATASET_UPDATED.value,
            "Mise à jour disponible",
            f"Une nouvelle version de {dataset.title} est disponible.",
            link,
            actor_id,
            background_tasks,
            f"Mise à jour — {dataset.title}",
            template_dataset_updated(dataset.title, link),
        )
    await db.commit()


async def notify_comment_reply(
    db: AsyncSession,
    parent_author_id: uuid.UUID,
    dataset_title: str,
    dataset_slug: str,
    actor_id: uuid.UUID,
    background_tasks: BackgroundTasks | None = None,
) -> None:
    link = f"{settings.frontend_url}/donnees/{dataset_slug}"
    await create_notification(
        db,
        parent_author_id,
        NotificationType.NEW_COMMENT.value,
        "Réponse à votre commentaire",
        f"Nouvelle réponse sur {dataset_title}.",
        link,
        actor_id,
        background_tasks,
        f"Réponse — {dataset_title}",
        template_new_comment(dataset_title, link),
    )
    await db.commit()


async def notify_dataset_approved(
    db: AsyncSession,
    email: str,
    dataset_title: str,
    user_id: uuid.UUID | None = None,
    background_tasks: BackgroundTasks | None = None,
) -> None:
    if user_id:
        await create_notification(
            db,
            user_id,
            NotificationType.DATASET_APPROVED.value,
            "Jeu approuvé",
            f"Votre jeu {dataset_title} a été publié.",
            None,
            None,
            background_tasks,
            f"Jeu approuvé — {dataset_title}",
            template_dataset_approved(dataset_title),
        )
        await db.commit()
    elif background_tasks:
        background_tasks.add_task(
            send_email,
            email,
            f"Jeu approuvé — {dataset_title}",
            template_dataset_approved(dataset_title),
        )
    else:
        logger.info("Notification: dataset approved — %s → %s", dataset_title, email)


async def notify_dataset_rejected(
    db: AsyncSession,
    email: str,
    dataset_title: str,
    reason: str,
    user_id: uuid.UUID | None = None,
    background_tasks: BackgroundTasks | None = None,
) -> None:
    if user_id:
        await create_notification(
            db,
            user_id,
            NotificationType.DATASET_REJECTED.value,
            "Jeu rejeté",
            f"{dataset_title} : {reason}",
            None,
            None,
            background_tasks,
            f"Jeu rejeté — {dataset_title}",
            template_dataset_rejected(dataset_title, reason),
        )
        await db.commit()
    elif background_tasks:
        background_tasks.add_task(
            send_email,
            email,
            f"Jeu rejeté — {dataset_title}",
            template_dataset_rejected(dataset_title, reason),
        )
    else:
        logger.info("Notification: dataset rejected — %s → %s (%s)", dataset_title, email, reason)


async def notify_report_resolved(
    db: AsyncSession,
    email: str,
    report_type: str,
    user_id: uuid.UUID | None = None,
    background_tasks: BackgroundTasks | None = None,
) -> None:
    if user_id:
        await create_notification(
            db,
            user_id,
            NotificationType.REPORT_RESOLVED.value,
            "Signalement résolu",
            "Votre signalement a été traité.",
            "/mon-compte/notifications",
            None,
            background_tasks,
            "Signalement résolu",
            template_report_resolved(report_type),
        )
        await db.commit()
    elif background_tasks:
        background_tasks.add_task(
            send_email, email, "Signalement résolu", template_report_resolved(report_type)
        )
    else:
        logger.info("Notification: report resolved — %s → %s", report_type, email)
