"""Reuses gallery and dataset associations."""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "007_reuses"
down_revision: Union[str, None] = "006_backoffice"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "reuses",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("title", sa.String(255), nullable=False),
        sa.Column("slug", sa.String(255), unique=True, nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("url", sa.String(1000), nullable=False),
        sa.Column("image_url", sa.String(1000), nullable=True),
        sa.Column("reuse_type", sa.String(50), nullable=False),
        sa.Column("author_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("status", sa.String(20), nullable=False, server_default="draft"),
        sa.Column("rejection_reason", sa.Text(), nullable=True),
        sa.Column("submitted_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_reuses_slug", "reuses", ["slug"])
    op.create_index("ix_reuses_status", "reuses", ["status"])
    op.create_index("ix_reuses_author_id", "reuses", ["author_id"])

    op.create_table(
        "reuse_datasets",
        sa.Column("reuse_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("reuses.id", ondelete="CASCADE"), primary_key=True),
        sa.Column("dataset_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("datasets.id", ondelete="CASCADE"), primary_key=True),
    )
    op.create_index("ix_reuse_datasets_dataset_id", "reuse_datasets", ["dataset_id"])


def downgrade() -> None:
    op.drop_table("reuse_datasets")
    op.drop_table("reuses")
