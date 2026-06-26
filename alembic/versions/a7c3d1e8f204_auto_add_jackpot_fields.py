"""auto add jackpot fields

Revision ID: a7c3d1e8f204
Revises: f3a1b9e2c047
Create Date: 2026-06-26

"""
from alembic import op
import sqlalchemy as sa

revision = 'a7c3d1e8f204'
down_revision = 'f3a1b9e2c047'
branch_labels = None
depends_on = None


def upgrade():
    # Jackpot card on both manager tables
    op.add_column('tcg_managers', sa.Column('jackpot_card_index', sa.Integer(), nullable=True))
    op.add_column('tcg_managers', sa.Column('jackpot_expires_at', sa.TIMESTAMP(), nullable=True))
    op.add_column('wrestling_managers', sa.Column('jackpot_card_index', sa.Integer(), nullable=True))
    op.add_column('wrestling_managers', sa.Column('jackpot_expires_at', sa.TIMESTAMP(), nullable=True))

    # Track which jackpot each user has already claimed
    op.add_column('card_collections', sa.Column('jackpot_claimed_expires_at', sa.TIMESTAMP(), nullable=True))
    op.add_column('wrestling_card_collections', sa.Column('jackpot_claimed_expires_at', sa.TIMESTAMP(), nullable=True))


def downgrade():
    op.drop_column('wrestling_card_collections', 'jackpot_claimed_expires_at')
    op.drop_column('card_collections', 'jackpot_claimed_expires_at')
    op.drop_column('wrestling_managers', 'jackpot_expires_at')
    op.drop_column('wrestling_managers', 'jackpot_card_index')
    op.drop_column('tcg_managers', 'jackpot_expires_at')
    op.drop_column('tcg_managers', 'jackpot_card_index')
