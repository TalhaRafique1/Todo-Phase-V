"""Create task_tag junction table

Revision ID: 002
Revises: 001
Create Date: 2026-02-18 12:01:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '002'
down_revision: Union[str, None] = '001'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Create task_tag junction table
    op.create_table('task_tag',
        sa.Column('task_id', sa.String(length=36), nullable=False),
        sa.Column('tag_id', sa.String(length=36), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.PrimaryKeyConstraint('task_id', 'tag_id'),
        sa.ForeignKeyConstraint(['task_id'], ['task.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['tag_id'], ['tag.id'], ondelete='CASCADE')
    )
    
    # Create indexes for efficient joins
    op.create_index('idx_task_tag_task_id', 'task_tag', ['task_id'])
    op.create_index('idx_task_tag_tag_id', 'task_tag', ['tag_id'])


def downgrade() -> None:
    op.drop_index('idx_task_tag_tag_id', table_name='task_tag')
    op.drop_index('idx_task_tag_task_id', table_name='task_tag')
    op.drop_table('task_tag')
