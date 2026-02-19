"""Migration to extend task table with new fields

Revision ID: 006
Revises: 005
Create Date: 2026-02-18 12:05:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '006'
down_revision: Union[str, None] = '005'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Add priority column (default 1 = Medium)
    op.add_column('task', sa.Column('priority', sa.Integer(), nullable=True, default=1))
    
    # Add due_date column
    op.add_column('task', sa.Column('due_date', sa.DateTime(), nullable=True))
    
    # Add recurrence_rule_id foreign key
    op.add_column('task', sa.Column('recurrence_rule_id', sa.String(length=36), nullable=True))
    op.create_foreign_key(
        'fk_task_recurrence_rule',
        'task', 'recurrence_rule',
        ['recurrence_rule_id'], ['id'],
        ondelete='SET NULL'
    )
    
    # Add search_vector column for full-text search (PostgreSQL specific)
    op.add_column('task', sa.Column('search_vector', sa.String(), nullable=True))
    
    # Set default priority for existing tasks
    op.execute("UPDATE task SET priority = 1 WHERE priority IS NULL")
    
    # Make priority NOT NULL after setting defaults
    op.alter_column('task', 'priority', nullable=False)
    
    # Create indexes for performance
    op.create_index('idx_task_user_priority', 'task', ['user_id', 'priority'])
    op.create_index('idx_task_user_due_date', 'task', ['user_id', 'due_date'])
    op.create_index('idx_task_user_completed', 'task', ['user_id', 'completed'])
    op.create_index('idx_task_recurrence_rule', 'task', ['recurrence_rule_id'])
    
    # Note: search_vector GIN index will be created separately with PostgreSQL-specific SQL


def downgrade() -> None:
    op.drop_index('idx_task_recurrence_rule', table_name='task')
    op.drop_index('idx_task_user_completed', table_name='task')
    op.drop_index('idx_task_user_due_date', table_name='task')
    op.drop_index('idx_task_user_priority', table_name='task')
    
    op.drop_constraint('fk_task_recurrence_rule', 'task', type_='foreignkey')
    op.drop_column('task', 'search_vector')
    op.drop_column('task', 'recurrence_rule_id')
    op.drop_column('task', 'due_date')
    op.drop_column('task', 'priority')
