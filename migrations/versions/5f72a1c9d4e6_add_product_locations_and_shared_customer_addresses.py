"""add product locations and allow shared customer addresses

Revision ID: 5f72a1c9d4e6
Revises: e9f15c7a2b41
Create Date: 2026-11-02 07:13:00.000000
"""
from alembic import op
import sqlalchemy as sa


revision = "5f72a1c9d4e6"
down_revision = "e9f15c7a2b41"
branch_labels = None
depends_on = None


def upgrade():
    inspector = sa.inspect(op.get_bind())
    product_columns = {
        column["name"] for column in inspector.get_columns("product")
    }
    if "location" not in product_columns:
        op.add_column(
            "product",
            sa.Column("location", sa.String(length=255), nullable=True),
        )

    customer_address_unique = next(
        (
            constraint
            for constraint in inspector.get_unique_constraints("customers")
            if constraint["column_names"] == ["cust_address"]
        ),
        None,
    )
    if customer_address_unique is not None:
        constraint_name = (
            customer_address_unique["name"] or "uq_customers_cust_address"
        )
        with op.batch_alter_table(
            "customers",
            naming_convention={"uq": "uq_%(table_name)s_%(column_0_name)s"},
        ) as batch_op:
            batch_op.drop_constraint(constraint_name, type_="unique")


def downgrade():
    inspector = sa.inspect(op.get_bind())
    product_columns = {
        column["name"] for column in inspector.get_columns("product")
    }
    if "location" in product_columns:
        op.drop_column("product", "location")

    customer_address_unique = next(
        (
            constraint
            for constraint in inspector.get_unique_constraints("customers")
            if constraint["column_names"] == ["cust_address"]
        ),
        None,
    )
    if customer_address_unique is None:
        with op.batch_alter_table(
            "customers",
            naming_convention={"uq": "uq_%(table_name)s_%(column_0_name)s"},
        ) as batch_op:
            batch_op.create_unique_constraint(
                "uq_customers_cust_address",
                ["cust_address"],
            )
