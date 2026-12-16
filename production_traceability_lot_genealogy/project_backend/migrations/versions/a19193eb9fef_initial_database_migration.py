"""Initial database migration

Revision ID: a19193eb9fef
Revises: 
Create Date: 2026-12-16 23:01:02.522177

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import mysql

# revision identifiers, used by Alembic.
revision = 'a19193eb9fef'
down_revision = None
branch_labels = None
depends_on = None



def upgrade():
    with op.batch_alter_table('lot', schema=None) as batch_op:
        batch_op.alter_column(
            'supplier_id',
            existing_type=mysql.VARCHAR(length=100),
            nullable=False
        )


def downgrade():
    with op.batch_alter_table('lot', schema=None) as batch_op:
        batch_op.alter_column(
            'supplier_id',
            existing_type=mysql.VARCHAR(length=100),
            nullable=True
        )
