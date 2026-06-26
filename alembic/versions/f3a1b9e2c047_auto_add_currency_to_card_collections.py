"""[AUTO:] Add currency column to card_collections and wrestling_card_collections

Revision ID: f3a1b9e2c047
Revises: 880003c966d5
Create Date: 2026-04-08 00:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'f3a1b9e2c047'
down_revision: Union[str, None] = 'df22899c5788'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        'card_collections',
        sa.Column('currency', sa.Integer(), nullable=False, server_default='0')
    )
    op.add_column(
        'wrestling_card_collections',
        sa.Column('currency', sa.Integer(), nullable=False, server_default='0')
    )


def downgrade() -> None:
    op.drop_column('card_collections', 'currency')
    op.drop_column('wrestling_card_collections', 'currency')
