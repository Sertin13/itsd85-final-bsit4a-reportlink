"""Add stable concern categories to reports.

Revision ID: a4c9d2e7f130
Revises: 01ad7aa7c2a5
Create Date: 2026-12-10
"""

import sqlalchemy as sa
from alembic import op

revision = "a4c9d2e7f130"
down_revision = "01ad7aa7c2a5"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("reports", sa.Column("category", sa.String(length=20), nullable=True))
    op.execute("UPDATE reports SET category = 'uncategorized' WHERE category IS NULL")
    op.alter_column("reports", "category", existing_type=sa.String(length=20), nullable=False)
    op.create_check_constraint(
        "ck_reports_category",
        "reports",
        "category IN ('appliance', 'electrical', 'plumbing', 'furniture', 'facility', "
        "'connectivity', 'sanitation', 'others', 'uncategorized')",
    )
    op.create_index(
        "ix_reports_location_category", "reports", ["location_id", "category"], unique=False
    )


def downgrade() -> None:
    # Dropping this column discards categories assigned after the upgrade.
    op.drop_index("ix_reports_location_category", table_name="reports")
    op.drop_constraint("ck_reports_category", "reports", type_="check")
    op.drop_column("reports", "category")
