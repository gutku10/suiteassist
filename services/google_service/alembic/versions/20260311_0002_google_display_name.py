"""Add google_name to credentials.

Revision ID: 20260311_0002
Revises: 20260310_0001
Create Date: 2026-03-11
"""

from alembic import op
import sqlalchemy as sa

revision = "20260311_0002"
down_revision = "20260310_0001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "google_credentials",
        sa.Column("google_name", sa.String(length=320), nullable=True),
        schema="google",
    )


def downgrade() -> None:
    op.drop_column("google_credentials", "google_name", schema="google")
