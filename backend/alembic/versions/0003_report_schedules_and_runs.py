"""Add report_schedules and report_runs tables

Revision ID: 0003_report_schedules_and_runs
Revises: 0002_notifications_and_ab_tests
Create Date: 2026-11-29
"""
from typing import Sequence, Union

from alembic import op

from core.database import ensure_schema

revision: str = "0003_report_schedules_and_runs"
down_revision: Union[str, Sequence[str], None] = "0002_notifications_and_ab_tests"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    bind = op.get_bind()
    ensure_schema(bind)


def downgrade() -> None:
    op.drop_table("report_runs")
    op.drop_table("report_schedules")
