"""Producer dashboard, audit trail, download events, platform settings."""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "006_backoffice"
down_revision: Union[str, None] = "005_catalog_search"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("datasets", sa.Column("submitted_at", sa.DateTime(timezone=True), nullable=True))

    op.create_table(
        "dataset_audit",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("dataset_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("datasets.id", ondelete="CASCADE"), nullable=False),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=True),
        sa.Column("action", sa.String(50), nullable=False),
        sa.Column("details", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_dataset_audit_dataset_id", "dataset_audit", ["dataset_id"])

    op.create_table(
        "download_events",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("dataset_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("datasets.id", ondelete="CASCADE"), nullable=False),
        sa.Column("downloaded_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_download_events_dataset_id", "download_events", ["dataset_id"])
    op.create_index("ix_download_events_downloaded_at", "download_events", ["downloaded_at"])

    op.create_table(
        "platform_settings",
        sa.Column("key", sa.String(100), primary_key=True),
        sa.Column("value", postgresql.JSONB(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )


def downgrade() -> None:
    op.drop_table("platform_settings")
    op.drop_index("ix_download_events_downloaded_at", "download_events")
    op.drop_index("ix_download_events_dataset_id", "download_events")
    op.drop_table("download_events")
    op.drop_index("ix_dataset_audit_dataset_id", "dataset_audit")
    op.drop_table("dataset_audit")
    op.drop_column("datasets", "submitted_at")
