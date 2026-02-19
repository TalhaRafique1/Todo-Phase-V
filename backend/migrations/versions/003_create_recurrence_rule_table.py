"""Create recurrence_rule table

Revision ID: 003
Revises: 002
Create Date: 2026-02-18 12:02:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '003'
down_revision: Union[str, None] = '002'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Create recurrence_rule table
    op.create_table('recurrence_rule',
        sa.Column('id', sa.String(length=36), nullable=False),
        sa.Column('task_id', sa.String(length=36), nullable=False),
        sa.Column('frequency', sa.String(length=10), nullable=False),
        sa.Column('interval', sa.Integer(), nullable=False, default=1),
        sa.Column('end_date', sa.DateTime(), nullable=True),
        sa.Column('days_of_week', sa.String(length=20), nullable=True),
        sa.Column('day_of_month', sa.Integer(), nullable=True),
        sa.Column('month_of_year', sa.Integer(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(), nullable=False, server_default=sa.func.now(), onupdate=sa.func.now()),
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(['task_id'], ['task.id'], ondelete='CASCADE'),
        sa.CheckConstraint('frequency IN (''DAILY'', ''WEEKLY'', ''MONTHLY'', ''YEARLY'')', name='ck_valid_frequency'),
        sa.CheckConstraint('interval >= 1', name='ck_valid_interval'),
        sa.CheckConstraint('day_of_month IS NULL OR (day_of_month >= 1 AND day_of_month <= 31)', name='ck_valid_day_of_month'),
        sa.CheckConstraint('month_of_year IS NULL OR (month_of_year >= 1 AND month_of_year <= 12)', name='ck_valid_month_of_year')
    )
    
    # Create indexes
    op.create_index('idx_recurrence_rule_task_id', 'recurrence_rule', ['task_id'], unique=True)
    op.create_index('idx_recurrence_rule_end_date', 'recurrence_rule', ['end_date'])


def downgrade() -> None:
    op.drop_index('idx_recurrence_rule_end_date', table_name='recurrence_rule')
    op.drop_index('idx_recurrence_rule_task_id', table_name='recurrence_rule')
    op.drop_table('recurrence_rule')
