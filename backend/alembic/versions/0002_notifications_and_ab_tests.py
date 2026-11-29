"""Add notifications and A/B price tests tables

Revision ID: 0002_notifications_and_ab_tests
Revises: 0001_baseline_schema
Create Date: 2026-11-29
"""
from typing import Sequence, Union

from alembic import op

from core.database import ensure_schema

revision: str = "0002_notifications_and_ab_tests"
down_revision: Union[str, Sequence[str], None] = "0001_baseline_schema"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    bind = op.get_bind()
    ensure_schema(bind)


def downgrade() -> None:
    bind = op.get_bind()
    op.drop_table("ab_tests")
    op.drop_table("notifications")
