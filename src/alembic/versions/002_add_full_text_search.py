"""Add full-text search for media

Revision ID: 002_add_full_text_search
Revises: 001_add_watch_history
Create Date: 2025-11-04 18:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import TSVECTOR


# revision identifiers, used by Alembic.
revision: str = '002_add_full_text_search'
down_revision: Union[str, None] = '001_add_watch_history'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column('media', sa.Column('ts_vector', TSVECTOR(), nullable=True))
    
    op.create_index(
        'ix_media_ts_vector',
        'media',
        ['ts_vector'],
        unique=False,
        postgresql_using='gin'
    )

    op.execute(
        """
        CREATE OR REPLACE FUNCTION media_tsvector_trigger() RETURNS trigger AS $$
        begin
            new.ts_vector :=
                setweight(to_tsvector('simple', coalesce(new.title, '')), 'A') ||
                setweight(to_tsvector('simple', coalesce(new.description, '')), 'B');
            return new;
        end
        $$ LANGUAGE plpgsql;
        """
    )

    op.execute(
        """
        CREATE TRIGGER tsvectorupdate BEFORE INSERT OR UPDATE
        ON media FOR EACH ROW EXECUTE FUNCTION media_tsvector_trigger();
        """
    )
    
    op.execute(
        """
        UPDATE media SET ts_vector = 
            setweight(to_tsvector('simple', coalesce(title, '')), 'A') ||
            setweight(to_tsvector('simple', coalesce(description, '')), 'B')
        WHERE ts_vector IS NULL;
        """
    )


def downgrade() -> None:
    op.execute("DROP TRIGGER IF EXISTS tsvectorupdate ON media;")
    op.execute("DROP FUNCTION IF EXISTS media_tsvector_trigger();")
    op.drop_index('ix_media_ts_vector', table_name='media')
    op.drop_column('media', 'ts_vector')