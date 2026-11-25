"""add persistent cart stock reservations

Revision ID: c84a1f2e7b39
Revises: 5f72a1c9d4e6
Create Date: 2026-11-02 08:40:00.000000
"""
from alembic import op
import sqlalchemy as sa


revision = "c84a1f2e7b39"
down_revision = "5f72a1c9d4e6"
branch_labels = None
depends_on = None


def upgrade():
    if "cart_reservation" not in sa.inspect(op.get_bind()).get_table_names():
        op.create_table(
            "cart_reservation",
            sa.Column("reservation_id", sa.Integer(), nullable=False),
            sa.Column("quantity", sa.Integer(), nullable=False),
            sa.Column("customer_id", sa.Integer(), nullable=False),
            sa.Column("product_id", sa.Integer(), nullable=False),
            sa.Column("order_id", sa.Integer(), nullable=True),
            sa.CheckConstraint(
                "quantity > 0",
                name="ck_cart_reservation_positive_quantity",
            ),
            sa.ForeignKeyConstraint(["customer_id"], ["customers.cust_id"]),
            sa.ForeignKeyConstraint(["product_id"], ["product.product_id"]),
            sa.ForeignKeyConstraint(["order_id"], ["customer_order.order_id"]),
            sa.PrimaryKeyConstraint("reservation_id"),
            sa.UniqueConstraint(
                "customer_id",
                "product_id",
                "order_id",
                name="uq_cart_reservation_customer_product_order",
            ),
        )


def downgrade():
    if "cart_reservation" in sa.inspect(op.get_bind()).get_table_names():
        op.drop_table("cart_reservation")
