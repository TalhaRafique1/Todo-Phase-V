"""Create tags table

Revision ID: 001
Revises: 
Create Date: 2026-02-18 12:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '001'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Create tag table
    op.create_table('tag',
        sa.Column('id', sa.String(length=36), nullable=False),
        sa.Column('user_id', sa.String(length=36), nullable=False),
        sa.Column('name', sa.String(length=50), nullable=False),
        sa.Column('color', sa.String(length=7), nullable=True, default='#6B7280'),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(['user_id'], ['user.id'], ondelete='CASCADE')
    )
    
    # Create index for user isolation and case-insensitive unique constraint
    op.create_index('idx_tag_user_id', 'tag', ['user_id'])
    op.create_index('idx_tag_user_name_lower', 'tag', ['user_id', sa.func.lower('name')], unique=True)


def downgrade() -> None:
    op.drop_index('idx_tag_user_name_lower', table_name='tag')
    op.drop_index('idx_tag_user_id', table_name='tag')
    op.drop_table('tag')
