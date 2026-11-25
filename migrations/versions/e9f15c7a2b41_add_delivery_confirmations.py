"""add delivery confirmations

Revision ID: e9f15c7a2b41
Revises: 7d4c2b9e61a3
Create Date: 2026-11-02 04:30:00.000000
"""
from alembic import op
import sqlalchemy as sa


revision = "e9f15c7a2b41"
down_revision = "7d4c2b9e61a3"
branch_labels = None
depends_on = None


def upgrade():
    if "delivery_confirmation" not in sa.inspect(op.get_bind()).get_table_names():
        op.create_table(
            "delivery_confirmation",
            sa.Column("confirmation_id", sa.Integer(), nullable=False),
            sa.Column("confirmer_type", sa.String(length=20), nullable=False),
            sa.Column("confirmer_id", sa.Integer(), nullable=False),
            sa.Column("confirmed_at", sa.DateTime(), nullable=False),
            sa.Column("order_id", sa.Integer(), nullable=False),
            sa.CheckConstraint(
                "confirmer_type IN ('transporter', 'customer', 'farmer')",
                name="ck_delivery_confirmation_type",
            ),
            sa.ForeignKeyConstraint(["order_id"], ["customer_order.order_id"]),
            sa.PrimaryKeyConstraint("confirmation_id"),
            sa.UniqueConstraint(
                "order_id",
                "confirmer_type",
                "confirmer_id",
                name="uq_delivery_confirmation_actor",
            ),
        )


def downgrade():
    if "delivery_confirmation" in sa.inspect(op.get_bind()).get_table_names():
        op.drop_table("delivery_confirmation")
