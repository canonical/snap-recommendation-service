"""add origin to snap

Revision ID: c3d4e5f6a7b8
Revises: a7b8c9d0e1f2
Create Date: 2026-12-04 12:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'c3d4e5f6a7b8'
down_revision = 'a7b8c9d0e1f2'
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table('snap', schema=None) as batch_op:
        batch_op.add_column(sa.Column('origin', sa.String(), nullable=True))


def downgrade():
    with op.batch_alter_table('snap', schema=None) as batch_op:
        batch_op.drop_column('origin')
