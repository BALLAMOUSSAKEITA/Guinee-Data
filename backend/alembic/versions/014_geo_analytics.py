"""Geolocation, analytics, reuse likes, scheduled publishing."""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "014_geo_analytics"
down_revision: Union[str, None] = "013_webhooks"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("datasets", sa.Column("bbox_min_lon", sa.Float(), nullable=True))
    op.add_column("datasets", sa.Column("bbox_min_lat", sa.Float(), nullable=True))
    op.add_column("datasets", sa.Column("bbox_max_lon", sa.Float(), nullable=True))
    op.add_column("datasets", sa.Column("bbox_max_lat", sa.Float(), nullable=True))
    op.add_column(
        "datasets",
        sa.Column("scheduled_publish_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index("ix_datasets_scheduled_publish_at", "datasets", ["scheduled_publish_at"])

    op.execute("""
        CREATE INDEX ix_datasets_coverage_gist ON datasets USING gist (
            ST_MakeEnvelope(bbox_min_lon, bbox_min_lat, bbox_max_lon, bbox_max_lat, 4326)
        ) WHERE bbox_min_lon IS NOT NULL
    """)

    op.create_table(
        "analytics_events",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("event_type", sa.String(50), nullable=False),
        sa.Column("metadata", postgresql.JSONB(), nullable=False, server_default="{}"),
        sa.Column("ip_hash", sa.String(64), nullable=True),
        sa.Column("country_code", sa.String(2), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
    )
    op.create_index("ix_analytics_events_event_type", "analytics_events", ["event_type"])
    op.create_index("ix_analytics_events_created_at", "analytics_events", ["created_at"])

    op.create_table(
        "reuse_likes",
        sa.Column(
            "user_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            primary_key=True,
        ),
        sa.Column(
            "reuse_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("reuses.id", ondelete="CASCADE"),
            primary_key=True,
        ),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_reuse_likes_reuse_id", "reuse_likes", ["reuse_id"])


def downgrade() -> None:
    op.drop_table("reuse_likes")
    op.drop_table("analytics_events")
    op.execute("DROP INDEX IF EXISTS ix_datasets_coverage_gist")
    op.drop_index("ix_datasets_scheduled_publish_at", table_name="datasets")
    op.drop_column("datasets", "scheduled_publish_at")
    op.drop_column("datasets", "bbox_max_lat")
    op.drop_column("datasets", "bbox_max_lon")
    op.drop_column("datasets", "bbox_min_lat")
    op.drop_column("datasets", "bbox_min_lon")
