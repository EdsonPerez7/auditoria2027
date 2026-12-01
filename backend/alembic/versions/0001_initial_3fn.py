"""Initial 3FN normalized schema for ISO/IEC 27001:2022 Continuous Audit Platform.

Revision ID: 0001_initial_3fn
Revises:
Create Date: 2026-12-01
"""

from alembic import op
from app.infrastructure.database import models  # noqa: F401
from app.infrastructure.database.session import Base

revision = "0001_initial_3fn"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    bind = op.get_bind()
    Base.metadata.create_all(bind=bind)


def downgrade() -> None:
    bind = op.get_bind()
    Base.metadata.drop_all(bind=bind)

