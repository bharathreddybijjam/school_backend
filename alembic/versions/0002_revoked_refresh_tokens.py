"""add revoked refresh tokens table

Revision ID: 0002_revoked_refresh_tokens
Revises: 0001_init
Create Date: 2026-03-07
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


revision = "0002_revoked_refresh_tokens"
down_revision = "0001_init"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "revoked_refresh_tokens",
        sa.Column("id", postgresql.UUID(as_uuid=False), primary_key=True),
        sa.Column("token_hash", sa.String(length=64), nullable=False),
        sa.Column("user_id", postgresql.UUID(as_uuid=False), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("revoked_reason", sa.String(length=32), nullable=False, server_default="logout"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_revoked_refresh_tokens_token_hash", "revoked_refresh_tokens", ["token_hash"], unique=True)
    op.create_index("ix_revoked_refresh_tokens_user_id", "revoked_refresh_tokens", ["user_id"], unique=False)
    op.create_index("ix_revoked_refresh_tokens_expires_at", "revoked_refresh_tokens", ["expires_at"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_revoked_refresh_tokens_expires_at", table_name="revoked_refresh_tokens")
    op.drop_index("ix_revoked_refresh_tokens_user_id", table_name="revoked_refresh_tokens")
    op.drop_index("ix_revoked_refresh_tokens_token_hash", table_name="revoked_refresh_tokens")
    op.drop_table("revoked_refresh_tokens")
