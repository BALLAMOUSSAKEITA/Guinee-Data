"""Migration 015 — qualité datasets et actualités."""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "015_quality_news"
down_revision: Union[str, None] = "014_geo_analytics"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("datasets", sa.Column("quality_score", sa.Integer(), nullable=True))
    op.add_column("datasets", sa.Column("quality_details", postgresql.JSONB(), nullable=True))

    op.create_table(
        "news_articles",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("title", sa.String(255), nullable=False),
        sa.Column("slug", sa.String(255), unique=True, nullable=False),
        sa.Column("excerpt", sa.Text(), nullable=False),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("article_type", sa.String(30), nullable=False, server_default="news"),
        sa.Column("status", sa.String(20), nullable=False, server_default="draft", index=True),
        sa.Column(
            "author_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column("published_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_news_articles_slug", "news_articles", ["slug"])


def downgrade() -> None:
    op.drop_table("news_articles")
    op.drop_column("datasets", "quality_details")
    op.drop_column("datasets", "quality_score")
