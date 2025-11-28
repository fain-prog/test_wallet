"""create wallets table

Revision ID: 0001_create_wallets
Revises:
Create Date: 2025-01-01 00:00:00.000000
"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = '0001_create_wallets'
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        'wallets',
        sa.Column('id', sa.Integer, primary_key=True, autoincrement=True),
        sa.Column('uuid', sa.String(length=36), nullable=False, unique=True),
        sa.Column('balance', sa.BigInteger, nullable=False, server_default='0'),
    )


def downgrade():
    op.drop_table('wallets')
