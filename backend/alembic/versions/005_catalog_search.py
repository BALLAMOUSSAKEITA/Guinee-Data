"""Catalog search: full-text index, view and download counters."""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "005_catalog_search"
down_revision: Union[str, None] = "004_resource_versions"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("datasets", sa.Column("view_count", sa.Integer(), nullable=False, server_default="0"))
    op.add_column("datasets", sa.Column("download_count", sa.Integer(), nullable=False, server_default="0"))
    op.add_column("datasets", sa.Column("search_vector", postgresql.TSVECTOR(), nullable=True))

    op.execute("""
        UPDATE datasets SET search_vector =
            to_tsvector('french',
                coalesce(title, '') || ' ' ||
                coalesce(description, '') || ' ' ||
                coalesce(array_to_string(keywords, ' '), '')
            )
    """)

    op.create_index("ix_datasets_search_vector", "datasets", ["search_vector"], postgresql_using="gin")


def downgrade() -> None:
    op.drop_index("ix_datasets_search_vector", "datasets")
    op.drop_column("datasets", "search_vector")
    op.drop_column("datasets", "download_count")
    op.drop_column("datasets", "view_count")
