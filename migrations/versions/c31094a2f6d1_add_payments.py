"""add Paystack payments

Revision ID: c31094a2f6d1
Revises: 9560bf729e0e
Create Date: 2026-11-01 22:40:00.000000
"""
from alembic import op
import sqlalchemy as sa


revision = "c31094a2f6d1"
down_revision = "9560bf729e0e"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "payment",
        sa.Column("payment_id", sa.Integer(), nullable=False),
        sa.Column("reference", sa.String(length=100), nullable=False),
        sa.Column("amount_kobo", sa.Integer(), nullable=False),
        sa.Column("currency", sa.String(length=3), nullable=False),
        sa.Column("status", sa.String(length=20), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("order_id", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(["order_id"], ["customer_order.order_id"]),
        sa.PrimaryKeyConstraint("payment_id"),
        sa.UniqueConstraint("order_id"),
        sa.UniqueConstraint("reference"),
    )


def downgrade():
    op.drop_table("payment")
