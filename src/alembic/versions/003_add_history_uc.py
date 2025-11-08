"""Add unique constraint to history (short name)

Revision ID: 003_add_history_uc
Revises: 002_add_full_text_search
Create Date: 2025-11-08 17:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '003_add_history_uc' 
down_revision: Union[str, None] = '002_add_full_text_search'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:    
    op.create_unique_constraint(
        '_profile_media_episode_uc',
        'watch_history', 
        ['profile_id', 'media_id', 'episode_id']
    )


def downgrade() -> None:
    op.drop_constraint('_profile_media_episode_uc', 'watch_history', type_='unique')
