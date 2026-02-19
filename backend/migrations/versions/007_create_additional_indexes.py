"""Create additional performance indexes

Revision ID: 007
Revises: 006
Create Date: 2026-02-18 12:06:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '007'
down_revision: Union[str, None] = '006'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Create GIN index for full-text search (PostgreSQL specific)
    # Note: This requires PostgreSQL
    op.execute('CREATE INDEX IF NOT EXISTS idx_task_search_vector ON task USING GIN (to_tsvector(\'english\', COALESCE(title, \'\') || \' \' || COALESCE(description, \'\')))')
    
    # Create composite index for tag filtering
    op.create_index('idx_task_tag_composite', 'task_tag', ['task_id', 'tag_id'])
    
    # Create index for reminder scheduling
    op.create_index('idx_reminder_sent', 'reminder', ['is_sent', 'reminder_datetime'])
    
    # Create index for event queries by type and time
    op.create_index('idx_task_event_type_time', 'task_event', ['event_type', 'occurred_at'])


def downgrade() -> None:
    op.drop_index('idx_task_event_type_time', table_name='task_event')
    op.drop_index('idx_reminder_sent', table_name='reminder')
    op.drop_index('idx_task_tag_composite', table_name='task_tag')
    op.execute('DROP INDEX IF EXISTS idx_task_search_vector')
