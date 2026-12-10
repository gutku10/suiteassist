"""Create google credentials and oauth state tables.

Revision ID: 20260310_0001
Revises:
Create Date: 2026-03-10 00:00:00
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "20260310_0001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("CREATE SCHEMA IF NOT EXISTS google")
    op.create_table(
        "google_credentials",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("user_id", sa.String(length=128), nullable=False),
        sa.Column("google_email", sa.String(length=320), nullable=True),
        sa.Column("encrypted_access_token", sa.Text(), nullable=False),
        sa.Column("encrypted_refresh_token", sa.Text(), nullable=True),
        sa.Column("token_expiry", sa.DateTime(timezone=True), nullable=True),
        sa.Column("scopes", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("user_id"),
        schema="google",
    )
    op.create_index(
        "ix_google_google_credentials_user_id",
        "google_credentials",
        ["user_id"],
        unique=False,
        schema="google",
    )
    op.create_table(
        "oauth_states",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("state", sa.String(length=128), nullable=False),
        sa.Column("user_id", sa.String(length=128), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("state"),
        schema="google",
    )
    op.create_index(
        "ix_google_oauth_states_state",
        "oauth_states",
        ["state"],
        unique=False,
        schema="google",
    )
    op.create_index(
        "ix_google_oauth_states_user_id",
        "oauth_states",
        ["user_id"],
        unique=False,
        schema="google",
    )


def downgrade() -> None:
    op.drop_index("ix_google_oauth_states_user_id", table_name="oauth_states", schema="google")
    op.drop_index("ix_google_oauth_states_state", table_name="oauth_states", schema="google")
    op.drop_table("oauth_states", schema="google")
    op.drop_index("ix_google_google_credentials_user_id", table_name="google_credentials", schema="google")
    op.drop_table("google_credentials", schema="google")
