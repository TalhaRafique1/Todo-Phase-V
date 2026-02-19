"""Create reminder table

Revision ID: 004
Revises: 003
Create Date: 2026-02-18 12:03:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '004'
down_revision: Union[str, None] = '003'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Create reminder table
    op.create_table('reminder',
        sa.Column('id', sa.String(length=36), nullable=False),
        sa.Column('task_id', sa.String(length=36), nullable=False),
        sa.Column('user_id', sa.String(length=36), nullable=False),
        sa.Column('reminder_datetime', sa.DateTime(), nullable=False),
        sa.Column('delivery_method', sa.String(length=20), nullable=False, default='in_app'),
        sa.Column('is_sent', sa.Boolean(), nullable=False, default=False),
        sa.Column('message', sa.String(length=255), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.Column('sent_at', sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(['task_id'], ['task.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['user_id'], ['user.id'], ondelete='CASCADE'),
        sa.CheckConstraint('delivery_method IN (''in_app'', ''email'')', name='ck_valid_delivery_method')
    )
    
    # Create indexes
    op.create_index('idx_reminder_task_id', 'reminder', ['task_id'])
    op.create_index('idx_reminder_user_id', 'reminder', ['user_id'])
    op.create_index('idx_reminder_datetime', 'reminder', ['reminder_datetime'])
    op.create_index('idx_reminder_user_unsent', 'reminder', ['user_id', 'is_sent'])


def downgrade() -> None:
    op.drop_index('idx_reminder_user_unsent', table_name='reminder')
    op.drop_index('idx_reminder_datetime', table_name='reminder')
    op.drop_index('idx_reminder_user_id', table_name='reminder')
    op.drop_index('idx_reminder_task_id', table_name='reminder')
    op.drop_table('reminder')
