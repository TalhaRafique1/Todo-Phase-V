"""Create task_event table for audit logging

Revision ID: 005
Revises: 004
Create Date: 2026-02-18 12:04:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '005'
down_revision: Union[str, None] = '004'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Create task_event table
    op.create_table('task_event',
        sa.Column('id', sa.String(length=36), nullable=False),
        sa.Column('task_id', sa.String(length=36), nullable=False),
        sa.Column('user_id', sa.String(length=36), nullable=False),
        sa.Column('event_type', sa.String(length=50), nullable=False),
        sa.Column('correlation_id', sa.String(length=36), nullable=False),
        sa.Column('before_state', sa.JSON(), nullable=True),
        sa.Column('after_state', sa.JSON(), nullable=True),
        sa.Column('metadata', sa.JSON(), nullable=True),
        sa.Column('occurred_at', sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(['task_id'], ['task.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['user_id'], ['user.id'], ondelete='CASCADE'),
        sa.CheckConstraint('event_type IN (''TASK_CREATED'', ''TASK_UPDATED'', ''TASK_DELETED'', ''TASK_COMPLETED'', ''TASK_RECURRED'')', name='ck_valid_event_type')
    )
    
    # Create indexes for efficient querying
    op.create_index('idx_task_event_task_id', 'task_event', ['task_id'])
    op.create_index('idx_task_event_user_id', 'task_event', ['user_id'])
    op.create_index('idx_task_event_occurred_at', 'task_event', ['occurred_at'])
    op.create_index('idx_task_event_event_type', 'task_event', ['event_type'])
    op.create_index('idx_task_event_correlation', 'task_event', ['correlation_id'])


def downgrade() -> None:
    op.drop_index('idx_task_event_correlation', table_name='task_event')
    op.drop_index('idx_task_event_event_type', table_name='task_event')
    op.drop_index('idx_task_event_occurred_at', table_name='task_event')
    op.drop_index('idx_task_event_user_id', table_name='task_event')
    op.drop_index('idx_task_event_task_id', table_name='task_event')
    op.drop_table('task_event')
