
"""Add lot reference to production orders.

Revision ID: 3fec8b378d29
Revises: 3276cf49a547
"""

from alembic import op
import sqlalchemy as sa

revision = "3fec8b378d29"
down_revision = "3276cf49a547"
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table("production_order") as batch_op:
        batch_op.add_column(
            sa.Column("lot_id", sa.String(length=36), nullable=True)
        )
        batch_op.create_foreign_key(
            "fk_production_order_lot_id_lot",
            "lot",
            ["lot_id"],
            ["lot_id"]
        )


def downgrade():
    with op.batch_alter_table("production_order") as batch_op:
        batch_op.drop_constraint(
            "fk_production_order_lot_id_lot",
            type_="foreignkey"
        )
        batch_op.drop_column("lot_id")
