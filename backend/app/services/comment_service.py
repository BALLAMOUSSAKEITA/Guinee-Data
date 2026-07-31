import uuid
from datetime import datetime, timezone

from fastapi import HTTPException
from sqlalchemy import func, select, update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.permissions import RoleName
from app.core.rate_limit import check_comment_rate_limit
from app.models import Comment, Dataset, PlatformSetting, Reuse, User
from app.schemas.community import CommentCreate, CommentStatus
from app.schemas.dataset import DatasetStatus
from app.schemas.reuse import ReuseStatus
from app.utils.sanitize import sanitize_comment_content

DEFAULT_BLOCKED_WORDS = ["spam", "viagra", "casino"]


async def _get_blocked_words(db: AsyncSession) -> list[str]:
    row = await db.get(PlatformSetting, "blocked_words")
    if row and isinstance(row.value, dict):
        words = row.value.get("v", [])
        if isinstance(words, list):
            return [str(w).lower() for w in words]
    return DEFAULT_BLOCKED_WORDS


def _contains_blocked_word(content: str, blocked: list[str]) -> bool:
    lower = content.lower()
    return any(word in lower for word in blocked if word)


def _author_dict(user: User) -> dict:
    return {
        "id": user.id,
        "email": user.email,
        "first_name": user.first_name,
        "last_name": user.last_name,
    }


def _serialize_comment(comment: Comment, replies: list[Comment] | None = None) -> dict:
    return {
        "id": comment.id,
        "content": comment.content,
        "status": comment.status,
        "is_solution": comment.is_solution,
        "created_at": comment.created_at,
        "author": _author_dict(comment.author),
        "replies": [
            {
                "id": r.id,
                "content": r.content,
                "status": r.status,
                "is_solution": r.is_solution,
                "created_at": r.created_at,
                "author": _author_dict(r.author),
                "replies": [],
            }
            for r in (replies or [])
            if r.status == CommentStatus.VISIBLE.value
        ],
    }


def _is_admin(user: User) -> bool:
    return any(ur.role.name == RoleName.ADMIN.value for ur in user.roles)


async def _get_published_dataset(db: AsyncSession, slug: str) -> Dataset:
    dataset = await db.scalar(select(Dataset).where(Dataset.slug == slug))
    if dataset is None or dataset.status != DatasetStatus.PUBLISHED.value:
        raise HTTPException(status_code=404, detail="Jeu de données introuvable")
    return dataset


async def _get_published_reuse(db: AsyncSession, slug: str) -> Reuse:
    reuse = await db.scalar(select(Reuse).where(Reuse.slug == slug))
    if reuse is None or reuse.status != ReuseStatus.PUBLISHED.value:
        raise HTTPException(status_code=404, detail="Réutilisation introuvable")
    return reuse


async def list_dataset_comments(
    db: AsyncSession, slug: str, page: int = 1, page_size: int = 20, sort: str = "date"
) -> dict:
    dataset = await _get_published_dataset(db, slug)
    base_filter = (
        Comment.dataset_id == dataset.id,
        Comment.parent_id.is_(None),
        Comment.status == CommentStatus.VISIBLE.value,
    )

    total = int(
        await db.scalar(select(func.count(Comment.id)).where(*base_filter)) or 0
    )

    query = (
        select(Comment)
        .options(selectinload(Comment.author))
        .where(*base_filter)
    )
    if sort == "popular":
        reply_subq = (
            select(Comment.parent_id.label("pid"), func.count().label("cnt"))
            .where(Comment.status == CommentStatus.VISIBLE.value, Comment.parent_id.isnot(None))
            .group_by(Comment.parent_id)
            .subquery()
        )
        query = query.outerjoin(reply_subq, Comment.id == reply_subq.c.pid).order_by(
            func.coalesce(reply_subq.c.cnt, 0).desc(),
            Comment.created_at.desc(),
        )
    else:
        query = query.order_by(Comment.created_at.desc())

    result = await db.execute(
        query.offset((page - 1) * page_size).limit(page_size)
    )
    roots = list(result.scalars().all())

    items = []
    for root in roots:
        replies_result = await db.execute(
            select(Comment)
            .options(selectinload(Comment.author))
            .where(
                Comment.parent_id == root.id,
                Comment.status == CommentStatus.VISIBLE.value,
            )
            .order_by(Comment.created_at.asc())
        )
        items.append(_serialize_comment(root, list(replies_result.scalars().all())))

    return {"items": items, "total": total, "page": page, "page_size": page_size}


async def list_reuse_comments(
    db: AsyncSession, slug: str, page: int = 1, page_size: int = 20
) -> dict:
    reuse = await _get_published_reuse(db, slug)
    base_filter = (
        Comment.reuse_id == reuse.id,
        Comment.parent_id.is_(None),
        Comment.status == CommentStatus.VISIBLE.value,
    )
    total = int(
        await db.scalar(select(func.count(Comment.id)).where(*base_filter)) or 0
    )
    result = await db.execute(
        select(Comment)
        .options(selectinload(Comment.author))
        .where(*base_filter)
        .order_by(Comment.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    roots = list(result.scalars().all())
    items = []
    for root in roots:
        replies_result = await db.execute(
            select(Comment)
            .options(selectinload(Comment.author))
            .where(
                Comment.parent_id == root.id,
                Comment.status == CommentStatus.VISIBLE.value,
            )
            .order_by(Comment.created_at.asc())
        )
        items.append(_serialize_comment(root, list(replies_result.scalars().all())))
    return {"items": items, "total": total, "page": page, "page_size": page_size}


async def create_dataset_comment(
    db: AsyncSession,
    slug: str,
    user: User,
    data: CommentCreate,
    background_tasks=None,
) -> dict:
    check_comment_rate_limit(str(user.id))
    dataset = await _get_published_dataset(db, slug)
    blocked = await _get_blocked_words(db)
    if _contains_blocked_word(data.content, blocked):
        raise HTTPException(status_code=400, detail="Contenu non autorisé")

    parent = None
    if data.parent_id:
        parent = await db.get(Comment, data.parent_id)
        if parent is None or parent.dataset_id != dataset.id or parent.parent_id is not None:
            raise HTTPException(status_code=400, detail="Commentaire parent invalide")

    content = sanitize_comment_content(data.content)
    comment = Comment(
        user_id=user.id,
        dataset_id=dataset.id,
        parent_id=data.parent_id,
        content=content,
        status=CommentStatus.VISIBLE.value,
    )
    db.add(comment)
    await db.commit()
    loaded = await db.scalar(
        select(Comment)
        .options(selectinload(Comment.author))
        .where(Comment.id == comment.id)
    )
    assert loaded is not None

    if parent and parent.user_id != user.id:
        from app.services.notification_service import notify_comment_reply

        await notify_comment_reply(
            db, parent.user_id, dataset.title, dataset.slug, user.id, background_tasks
        )

    return _serialize_comment(loaded)


async def create_reuse_comment(
    db: AsyncSession, slug: str, user: User, data: CommentCreate
) -> dict:
    check_comment_rate_limit(str(user.id))
    reuse = await _get_published_reuse(db, slug)
    blocked = await _get_blocked_words(db)
    if _contains_blocked_word(data.content, blocked):
        raise HTTPException(status_code=400, detail="Contenu non autorisé")

    parent = None
    if data.parent_id:
        parent = await db.get(Comment, data.parent_id)
        if parent is None or parent.reuse_id != reuse.id or parent.parent_id is not None:
            raise HTTPException(status_code=400, detail="Commentaire parent invalide")

    content = sanitize_comment_content(data.content)
    comment = Comment(
        user_id=user.id,
        reuse_id=reuse.id,
        parent_id=data.parent_id,
        content=content,
        status=CommentStatus.VISIBLE.value,
    )
    db.add(comment)
    await db.commit()
    loaded = await db.scalar(
        select(Comment)
        .options(selectinload(Comment.author))
        .where(Comment.id == comment.id)
    )
    assert loaded is not None
    return _serialize_comment(loaded)


async def delete_comment(db: AsyncSession, comment_id: uuid.UUID, user: User) -> None:
    comment = await db.get(Comment, comment_id)
    if comment is None or comment.status == CommentStatus.DELETED.value:
        raise HTTPException(status_code=404, detail="Commentaire introuvable")
    if comment.user_id != user.id and not _is_admin(user):
        raise HTTPException(status_code=403, detail="Permissions insuffisantes")
    comment.status = CommentStatus.DELETED.value
    await db.commit()


async def hide_comment(db: AsyncSession, comment_id: uuid.UUID) -> None:
    comment = await db.get(Comment, comment_id)
    if comment is None:
        raise HTTPException(status_code=404, detail="Commentaire introuvable")
    comment.status = CommentStatus.HIDDEN.value
    await db.commit()


async def mark_comment_solution(
    db: AsyncSession, comment_id: uuid.UUID, user: User
) -> dict:
    comment = await db.scalar(
        select(Comment)
        .options(selectinload(Comment.author))
        .where(Comment.id == comment_id)
    )
    if comment is None or comment.status != CommentStatus.VISIBLE.value:
        raise HTTPException(status_code=404, detail="Commentaire introuvable")
    if comment.dataset_id is None:
        raise HTTPException(status_code=400, detail="Réservé aux discussions de jeux de données")

    dataset = await db.get(Dataset, comment.dataset_id)
    if dataset is None:
        raise HTTPException(status_code=404, detail="Jeu introuvable")

    from app.services.dataset_service import PUBLISH_ROLES
    from app.models import OrganizationMember

    is_producer = await db.scalar(
        select(OrganizationMember).where(
            OrganizationMember.organization_id == dataset.organization_id,
            OrganizationMember.user_id == user.id,
            OrganizationMember.role.in_(list(PUBLISH_ROLES)),
        )
    )
    if not is_producer and not _is_admin(user):
        raise HTTPException(status_code=403, detail="Permissions insuffisantes")

    await db.execute(
        update(Comment)
        .where(Comment.dataset_id == dataset.id, Comment.is_solution.is_(True))
        .values(is_solution=False)
    )

    comment.is_solution = True
    await db.commit()
    await db.refresh(comment, ["author"])
    return _serialize_comment(comment)
