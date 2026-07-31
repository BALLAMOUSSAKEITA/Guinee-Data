import uuid
from datetime import datetime, timezone

from fastapi import HTTPException
from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models import Dataset, Reuse, ReuseDataset, ReuseLike, User
from app.schemas.dataset import DatasetStatus
from app.schemas.reuse import ReuseCreate, ReuseStatus, ReuseUpdate
from app.utils.slug import unique_slug


def _author_summary(user: User | None) -> dict | None:
    if user is None:
        return None
    return {
        "id": user.id,
        "email": user.email,
        "first_name": user.first_name,
        "last_name": user.last_name,
    }


def serialize_reuse(
    reuse: Reuse,
    *,
    like_count: int = 0,
    liked_by_user: bool = False,
) -> dict:
    return {
        "id": reuse.id,
        "title": reuse.title,
        "slug": reuse.slug,
        "description": reuse.description,
        "url": reuse.url,
        "image_url": reuse.image_url,
        "reuse_type": reuse.reuse_type,
        "status": reuse.status,
        "rejection_reason": reuse.rejection_reason,
        "submitted_at": reuse.submitted_at,
        "created_at": reuse.created_at,
        "updated_at": reuse.updated_at,
        "author": _author_summary(reuse.author),
        "datasets": [
            {"id": d.id, "title": d.title, "slug": d.slug}
            for d in (reuse.datasets or [])
        ],
        "like_count": like_count,
        "liked_by_user": liked_by_user,
    }


async def _like_count(db: AsyncSession, reuse_id: uuid.UUID) -> int:
    return int(
        await db.scalar(select(func.count()).select_from(ReuseLike).where(ReuseLike.reuse_id == reuse_id))
        or 0
    )


async def _user_liked(db: AsyncSession, reuse_id: uuid.UUID, user_id: uuid.UUID) -> bool:
    return (
        await db.scalar(
            select(ReuseLike.user_id).where(
                ReuseLike.reuse_id == reuse_id,
                ReuseLike.user_id == user_id,
            )
        )
        is not None
    )


async def serialize_reuse_with_likes(
    db: AsyncSession, reuse: Reuse, user: User | None = None
) -> dict:
    count = await _like_count(db, reuse.id)
    liked = await _user_liked(db, reuse.id, user.id) if user else False
    return serialize_reuse(reuse, like_count=count, liked_by_user=liked)


async def _get_reuse_by_slug(db: AsyncSession, slug: str) -> Reuse | None:
    return await db.scalar(
        select(Reuse)
        .options(
            selectinload(Reuse.author),
            selectinload(Reuse.datasets),
        )
        .where(Reuse.slug == slug)
    )


async def _validate_datasets(db: AsyncSession, dataset_ids: list[uuid.UUID]) -> list[Dataset]:
    result = await db.scalars(
        select(Dataset).where(
            Dataset.id.in_(dataset_ids),
            Dataset.status == DatasetStatus.PUBLISHED.value,
        )
    )
    datasets = list(result.all())
    if len(datasets) != len(dataset_ids):
        raise HTTPException(
            status_code=400,
            detail="Tous les jeux associés doivent être publiés et existants",
        )
    return datasets


async def _set_datasets(db: AsyncSession, reuse: Reuse, dataset_ids: list[uuid.UUID]) -> None:
    datasets = await _validate_datasets(db, dataset_ids)
    await db.execute(
        ReuseDataset.__table__.delete().where(ReuseDataset.reuse_id == reuse.id)
    )
    for ds in datasets:
        db.add(ReuseDataset(reuse_id=reuse.id, dataset_id=ds.id))


def _is_platform_admin(user: User) -> bool:
    from app.core.permissions import RoleName

    return any(ur.role.name == RoleName.ADMIN.value for ur in user.roles)


async def list_reuses(
    db: AsyncSession,
    page: int = 1,
    page_size: int = 20,
    q: str | None = None,
    reuse_type: str | None = None,
    theme_slug: str | None = None,
    status: str | None = ReuseStatus.PUBLISHED.value,
    author_id: uuid.UUID | None = None,
    sort: str = "recent",
) -> tuple[list[Reuse], int]:
    filters = []
    if status:
        filters.append(Reuse.status == status)
    if reuse_type:
        filters.append(Reuse.reuse_type == reuse_type)
    if author_id:
        filters.append(Reuse.author_id == author_id)
    if q and q.strip():
        term = f"%{q.strip()}%"
        filters.append(
            or_(Reuse.title.ilike(term), Reuse.description.ilike(term))
        )

    query = select(Reuse).options(
        selectinload(Reuse.author),
        selectinload(Reuse.datasets),
    )
    if theme_slug:
        from app.models import Theme

        query = (
            query.join(Reuse.datasets)
            .join(Dataset.themes)
            .where(Theme.slug == theme_slug)
        )

    if filters:
        query = query.where(*filters)

    count_q = select(func.count(func.distinct(Reuse.id))).select_from(Reuse)
    if theme_slug:
        from app.models import Theme

        count_q = (
            count_q.join(Reuse.datasets)
            .join(Dataset.themes)
            .where(Theme.slug == theme_slug)
        )
    if filters:
        count_q = count_q.where(*filters)
    total = await db.scalar(count_q) or 0

    like_count_expr = (
        select(func.count())
        .select_from(ReuseLike)
        .where(ReuseLike.reuse_id == Reuse.id)
        .correlate(Reuse)
        .scalar_subquery()
    )

    order_clause = Reuse.created_at.desc()
    query = query.distinct()
    if sort == "popular":
        query = query.order_by(like_count_expr.desc(), Reuse.created_at.desc())
    else:
        query = query.order_by(order_clause)

    result = await db.execute(
        query.offset((page - 1) * page_size).limit(page_size)
    )
    return list(result.scalars().unique().all()), int(total)


async def toggle_like(db: AsyncSession, slug: str, user: User) -> dict:
    reuse = await _get_reuse_by_slug(db, slug)
    if reuse is None or reuse.status != ReuseStatus.PUBLISHED.value:
        raise HTTPException(status_code=404, detail="Réutilisation introuvable")

    existing = await db.scalar(
        select(ReuseLike).where(ReuseLike.reuse_id == reuse.id, ReuseLike.user_id == user.id)
    )
    if existing:
        await db.delete(existing)
        liked = False
    else:
        db.add(ReuseLike(user_id=user.id, reuse_id=reuse.id))
        liked = True
    await db.commit()
    count = await _like_count(db, reuse.id)
    return {"liked": liked, "like_count": count}


async def create_reuse(db: AsyncSession, user: User, data: ReuseCreate) -> Reuse:
    async def slug_exists(candidate: str) -> bool:
        return await db.scalar(select(Reuse.id).where(Reuse.slug == candidate)) is not None

    slug = await unique_slug(data.title, slug_exists)
    reuse = Reuse(
        title=data.title,
        slug=slug,
        description=data.description,
        url=str(data.url),
        reuse_type=data.reuse_type.value,
        author_id=user.id,
        status=ReuseStatus.DRAFT.value,
    )
    db.add(reuse)
    await db.flush()
    await _set_datasets(db, reuse, data.dataset_ids)
    await db.commit()
    loaded = await _get_reuse_by_slug(db, slug)
    assert loaded is not None
    return loaded


async def update_reuse(
    db: AsyncSession, slug: str, user: User, data: ReuseUpdate
) -> Reuse:
    reuse = await _get_reuse_by_slug(db, slug)
    if reuse is None:
        raise HTTPException(status_code=404, detail="Réutilisation introuvable")
    if reuse.author_id != user.id and not _is_platform_admin(user):
        raise HTTPException(status_code=403, detail="Permissions insuffisantes")
    if reuse.status == ReuseStatus.PUBLISHED.value and not _is_platform_admin(user):
        raise HTTPException(status_code=400, detail="Réutilisation publiée — modification limitée")

    if data.title is not None:
        reuse.title = data.title
    if data.description is not None:
        reuse.description = data.description
    if data.url is not None:
        reuse.url = str(data.url)
    if data.reuse_type is not None:
        reuse.reuse_type = data.reuse_type.value
    if data.dataset_ids is not None:
        await _set_datasets(db, reuse, data.dataset_ids)

    await db.commit()
    loaded = await _get_reuse_by_slug(db, slug)
    assert loaded is not None
    return loaded


async def get_reuse(
    db: AsyncSession, slug: str, user: User | None = None
) -> Reuse:
    reuse = await _get_reuse_by_slug(db, slug)
    if reuse is None:
        raise HTTPException(status_code=404, detail="Réutilisation introuvable")

    if reuse.status != ReuseStatus.PUBLISHED.value:
        if user is None:
            raise HTTPException(status_code=404, detail="Réutilisation introuvable")
        if reuse.author_id != user.id and not _is_platform_admin(user):
            raise HTTPException(status_code=404, detail="Réutilisation introuvable")
    return reuse


async def submit_reuse(db: AsyncSession, slug: str, user: User) -> Reuse:
    reuse = await _get_reuse_by_slug(db, slug)
    if reuse is None:
        raise HTTPException(status_code=404, detail="Réutilisation introuvable")
    if reuse.author_id != user.id:
        raise HTTPException(status_code=403, detail="Permissions insuffisantes")
    if reuse.status not in (ReuseStatus.DRAFT.value, ReuseStatus.REJECTED.value):
        raise HTTPException(status_code=400, detail="Statut incompatible avec la soumission")
    if not reuse.datasets:
        raise HTTPException(status_code=400, detail="Au moins un jeu de données requis")

    reuse.status = ReuseStatus.PENDING.value
    reuse.rejection_reason = None
    reuse.submitted_at = datetime.now(timezone.utc)
    await db.commit()
    loaded = await _get_reuse_by_slug(db, slug)
    assert loaded is not None
    return loaded


async def set_reuse_image(db: AsyncSession, slug: str, user: User, image_url: str) -> Reuse:
    reuse = await _get_reuse_by_slug(db, slug)
    if reuse is None:
        raise HTTPException(status_code=404, detail="Réutilisation introuvable")
    if reuse.author_id != user.id:
        raise HTTPException(status_code=403, detail="Permissions insuffisantes")
    reuse.image_url = image_url
    await db.commit()
    loaded = await _get_reuse_by_slug(db, slug)
    assert loaded is not None
    return loaded


async def approve_reuse(db: AsyncSession, slug: str) -> Reuse:
    reuse = await _get_reuse_by_slug(db, slug)
    if reuse is None:
        raise HTTPException(status_code=404, detail="Réutilisation introuvable")
    if reuse.status != ReuseStatus.PENDING.value:
        raise HTTPException(status_code=400, detail="Réutilisation non en attente")
    reuse.status = ReuseStatus.PUBLISHED.value
    reuse.rejection_reason = None
    await db.commit()
    loaded = await _get_reuse_by_slug(db, slug)
    assert loaded is not None
    return loaded


async def reject_reuse(db: AsyncSession, slug: str, reason: str) -> Reuse:
    reuse = await _get_reuse_by_slug(db, slug)
    if reuse is None:
        raise HTTPException(status_code=404, detail="Réutilisation introuvable")
    if reuse.status != ReuseStatus.PENDING.value:
        raise HTTPException(status_code=400, detail="Réutilisation non en attente")
    reuse.status = ReuseStatus.REJECTED.value
    reuse.rejection_reason = reason
    await db.commit()
    loaded = await _get_reuse_by_slug(db, slug)
    assert loaded is not None
    return loaded


async def list_dataset_reuses(db: AsyncSession, dataset_slug: str) -> list[Reuse]:
    dataset = await db.scalar(select(Dataset).where(Dataset.slug == dataset_slug))
    if dataset is None or dataset.status != DatasetStatus.PUBLISHED.value:
        raise HTTPException(status_code=404, detail="Jeu de données introuvable")

    result = await db.scalars(
        select(Reuse)
        .options(selectinload(Reuse.author), selectinload(Reuse.datasets))
        .join(Reuse.datasets)
        .where(
            Dataset.id == dataset.id,
            Reuse.status == ReuseStatus.PUBLISHED.value,
        )
        .order_by(Reuse.created_at.desc())
    )
    return list(result.unique().all())


async def count_published_reuses(db: AsyncSession) -> int:
    return int(
        await db.scalar(
            select(func.count(Reuse.id)).where(Reuse.status == ReuseStatus.PUBLISHED.value)
        )
        or 0
    )
