"""add delivery quotes, private bank accounts, responses and payouts

Revision ID: 7d4c2b9e61a3
Revises: c31094a2f6d1
Create Date: 2026-11-02 04:04:00.000000
"""
from alembic import op
import sqlalchemy as sa


revision = "7d4c2b9e61a3"
down_revision = "c31094a2f6d1"
branch_labels = None
depends_on = None


def upgrade():
    inspector = sa.inspect(op.get_bind())
    columns = {
        table: {column["name"] for column in inspector.get_columns(table)}
        for table in ("farmers", "transporters", "customer_order")
    }

    if "is_active" not in columns["farmers"]:
        op.add_column(
            "farmers",
            sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
        )
    if "is_active" not in columns["transporters"]:
        op.add_column(
            "transporters",
            sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
        )
    if "delivery_fee" not in columns["customer_order"]:
        op.add_column(
            "customer_order",
            sa.Column(
                "delivery_fee",
                sa.Numeric(precision=12, scale=2),
                nullable=False,
                server_default="0.00",
            ),
        )
    if "delivery_fee_quoted" not in columns["customer_order"]:
        op.add_column(
            "customer_order",
            sa.Column(
                "delivery_fee_quoted",
                sa.Boolean(),
                nullable=False,
                server_default=sa.false(),
            ),
        )

    payment_uniques = inspector.get_unique_constraints("payment")
    if any(unique["column_names"] == ["order_id"] for unique in payment_uniques):
        if op.get_bind().dialect.name == "mysql":
            foreign_keys = inspector.get_foreign_keys("payment")
            payment_order_fk = next(
                (
                    foreign_key
                    for foreign_key in foreign_keys
                    if foreign_key["constrained_columns"] == ["order_id"]
                    and foreign_key["referred_table"] == "customer_order"
                ),
                None,
            )
            if payment_order_fk is not None:
                op.drop_constraint(
                    payment_order_fk["name"],
                    "payment",
                    type_="foreignkey",
                )
            unique_name = next(
                unique["name"]
                for unique in payment_uniques
                if unique["column_names"] == ["order_id"]
            )
            op.drop_constraint(unique_name, "payment", type_="unique")
            if payment_order_fk is not None:
                op.create_foreign_key(
                    payment_order_fk["name"],
                    "payment",
                    "customer_order",
                    ["order_id"],
                    ["order_id"],
                )
        else:
            naming_convention = {"uq": "uq_%(table_name)s_%(column_0_name)s"}
            with op.batch_alter_table(
                "payment",
                naming_convention=naming_convention,
            ) as batch_op:
                batch_op.drop_constraint("uq_payment_order_id", type_="unique")

    existing_tables = set(sa.inspect(op.get_bind()).get_table_names())
    if "bank_account" not in existing_tables:
        op.create_table(
            "bank_account",
            sa.Column("bank_account_id", sa.Integer(), nullable=False),
            sa.Column("bank_name", sa.String(length=100), nullable=False),
            sa.Column("account_name", sa.String(length=150), nullable=False),
            sa.Column("account_number", sa.String(length=10), nullable=False),
            sa.Column("farmer_id", sa.Integer(), nullable=True),
            sa.Column("transporter_id", sa.Integer(), nullable=True),
            sa.CheckConstraint(
                "((farmer_id IS NOT NULL AND transporter_id IS NULL) OR "
                "(farmer_id IS NULL AND transporter_id IS NOT NULL))",
                name="ck_bank_account_single_owner",
            ),
            sa.ForeignKeyConstraint(["farmer_id"], ["farmers.fam_id"]),
            sa.ForeignKeyConstraint(["transporter_id"], ["transporters.trans_id"]),
            sa.PrimaryKeyConstraint("bank_account_id"),
            sa.UniqueConstraint("farmer_id"),
            sa.UniqueConstraint("transporter_id"),
        )

    if "payout" not in existing_tables:
        op.create_table(
            "payout",
            sa.Column("payout_id", sa.Integer(), nullable=False),
            sa.Column("gross_amount", sa.Numeric(precision=12, scale=2), nullable=False),
            sa.Column("commission_amount", sa.Numeric(precision=12, scale=2), nullable=False),
            sa.Column("net_amount", sa.Numeric(precision=12, scale=2), nullable=False),
            sa.Column("status", sa.String(length=20), nullable=False),
            sa.Column("external_reference", sa.String(length=100), nullable=True),
            sa.Column("created_at", sa.DateTime(), nullable=False),
            sa.Column("paid_at", sa.DateTime(), nullable=True),
            sa.Column("order_id", sa.Integer(), nullable=False),
            sa.Column("farmer_id", sa.Integer(), nullable=True),
            sa.Column("transporter_id", sa.Integer(), nullable=True),
            sa.CheckConstraint(
                "((farmer_id IS NOT NULL AND transporter_id IS NULL) OR "
                "(farmer_id IS NULL AND transporter_id IS NOT NULL))",
                name="ck_payout_single_recipient",
            ),
            sa.ForeignKeyConstraint(["farmer_id"], ["farmers.fam_id"]),
            sa.ForeignKeyConstraint(["order_id"], ["customer_order.order_id"]),
            sa.ForeignKeyConstraint(["transporter_id"], ["transporters.trans_id"]),
            sa.PrimaryKeyConstraint("payout_id"),
            sa.UniqueConstraint("order_id", "farmer_id", name="uq_payout_order_farmer"),
            sa.UniqueConstraint(
                "order_id",
                "transporter_id",
                name="uq_payout_order_transporter",
            ),
        )

    if "transporter_order_response" not in existing_tables:
        op.create_table(
            "transporter_order_response",
            sa.Column("response_id", sa.Integer(), nullable=False),
            sa.Column("response", sa.String(length=20), nullable=False),
            sa.Column("created_at", sa.DateTime(), nullable=False),
            sa.Column("order_id", sa.Integer(), nullable=False),
            sa.Column("transporter_id", sa.Integer(), nullable=False),
            sa.ForeignKeyConstraint(["order_id"], ["customer_order.order_id"]),
            sa.ForeignKeyConstraint(["transporter_id"], ["transporters.trans_id"]),
            sa.PrimaryKeyConstraint("response_id"),
            sa.UniqueConstraint(
                "order_id",
                "transporter_id",
                name="uq_transporter_order_response",
            ),
        )


def downgrade():
    op.drop_table("transporter_order_response")
    op.drop_table("payout")
    op.drop_table("bank_account")

    with op.batch_alter_table("payment") as batch_op:
        batch_op.create_unique_constraint("order_id", ["order_id"])

    with op.batch_alter_table("customer_order") as batch_op:
        batch_op.drop_column("delivery_fee_quoted")
        batch_op.drop_column("delivery_fee")

    with op.batch_alter_table("transporters") as batch_op:
        batch_op.drop_column("is_active")

    with op.batch_alter_table("farmers") as batch_op:
        batch_op.drop_column("is_active")
