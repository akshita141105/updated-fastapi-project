"""Convert highlights column to JSON

Revision ID: edf845c76b22
Revises: 5a6aa2a1cc95
Create Date: 2025-07-13 19:30:09.848767
"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers
revision: str = 'edf845c76b22'
down_revision: Union[str, Sequence[str], None] = '5a6aa2a1cc95'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

def upgrade() -> None:
    op.execute("""
        ALTER TABLE products
        ALTER COLUMN highlights
        TYPE JSON
        USING to_jsonb(highlights)
    """)

def downgrade() -> None:
    op.alter_column('products', 'highlights',
               existing_type=postgresql.JSON(astext_type=sa.Text()),
               type_=postgresql.ARRAY(sa.TEXT()),
               existing_nullable=True)