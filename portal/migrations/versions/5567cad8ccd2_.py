"""compatibility head

Revision ID: 5567cad8ccd2
Revises: 40346d48db35
Create Date: 2026-05-12

This revision preserves the historical Alembic head id while the real schema
baseline lives in 40346d48db35.

"""

revision = '5567cad8ccd2'
down_revision = '40346d48db35'
branch_labels = None
depends_on = None


def upgrade():
    pass


def downgrade():
    pass
