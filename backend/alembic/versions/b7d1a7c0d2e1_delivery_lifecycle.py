"""delivery lifecycle dispatch and verification fields

Revision ID: b7d1a7c0d2e1
Revises: 97b0476bbd14
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "b7d1a7c0d2e1"
down_revision: Union[str, None] = "97b0476bbd14"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("rider_profiles", sa.Column("vehicle_type", sa.String(length=32), nullable=True))
    op.add_column("rider_profiles", sa.Column("last_location_at", sa.DateTime(), nullable=True))
    op.add_column("rider_profiles", sa.Column("last_location_captured_at", sa.DateTime(), nullable=True))
    op.add_column("rider_profiles", sa.Column("last_latitude", sa.Numeric(10, 7), nullable=True))
    op.add_column("rider_profiles", sa.Column("last_longitude", sa.Numeric(10, 7), nullable=True))
    op.add_column("rider_profiles", sa.Column("location_sequence", sa.Integer(), server_default="0", nullable=False))

    op.add_column("orders", sa.Column("dispatch_deadline_at", sa.DateTime(), nullable=True))
    op.add_column("orders", sa.Column("dispatch_batch", sa.Integer(), server_default="1", nullable=False))
    op.add_column("orders", sa.Column("cancellation_reason", sa.Text(), nullable=True))
    op.add_column("orders", sa.Column("failure_reason", sa.Text(), nullable=True))
    op.add_column("orders", sa.Column("return_reason", sa.Text(), nullable=True))

    op.add_column("payments", sa.Column("cod_collected_amount", sa.Numeric(12, 2), nullable=True))
    op.add_column("payments", sa.Column("cod_collected_by", sa.String(length=36), nullable=True))
    op.add_column("payments", sa.Column("cod_collected_at", sa.DateTime(), nullable=True))
    op.add_column("payments", sa.Column("cod_remittance_status", sa.String(length=24), nullable=True))

    op.add_column("rider_locations", sa.Column("captured_at", sa.DateTime(), nullable=True))
    op.add_column("rider_locations", sa.Column("client_sequence", sa.Integer(), server_default="0", nullable=False))
    op.add_column("rider_offers", sa.Column("batch_number", sa.Integer(), server_default="1", nullable=False))
    op.add_column("rider_offers", sa.Column("closed_reason", sa.String(length=40), nullable=True))
    op.add_column("rider_offers", sa.Column("accepted_at", sa.DateTime(), nullable=True))
    op.add_column("rider_offers", sa.Column("accept_idempotency_key", sa.String(length=100), nullable=True))

    op.create_table(
        "pickup_verifications",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("order_id", sa.String(length=36), nullable=False),
        sa.Column("verified_by", sa.String(length=36), nullable=False),
        sa.Column("method", sa.String(length=24), nullable=False),
        sa.Column("proof_object_key", sa.String(length=500), nullable=True),
        sa.Column("verified_at", sa.DateTime(), server_default=sa.text("now()"), nullable=False),
        sa.Column("created_at", sa.DateTime(), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["order_id"], ["orders.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("order_id"),
    )
    op.create_index("ix_pickup_verifications_order_id", "pickup_verifications", ["order_id"])

    op.create_table(
        "delivery_verifications",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("order_id", sa.String(length=36), nullable=False),
        sa.Column("verified_by", sa.String(length=36), nullable=False),
        sa.Column("method", sa.String(length=24), nullable=False),
        sa.Column("proof_object_key", sa.String(length=500), nullable=True),
        sa.Column("verified_at", sa.DateTime(), server_default=sa.text("now()"), nullable=False),
        sa.Column("created_at", sa.DateTime(), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["order_id"], ["orders.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("order_id"),
    )
    op.create_index("ix_delivery_verifications_order_id", "delivery_verifications", ["order_id"])

    op.create_table(
        "delivery_proofs",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("order_id", sa.String(length=36), nullable=False),
        sa.Column("proof_type", sa.String(length=32), nullable=False),
        sa.Column("object_key", sa.String(length=500), nullable=False),
        sa.Column("uploaded_by", sa.String(length=36), nullable=False),
        sa.Column("created_at", sa.DateTime(), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["order_id"], ["orders.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_delivery_proofs_order_id", "delivery_proofs", ["order_id"])


def downgrade() -> None:
    op.drop_index("ix_delivery_proofs_order_id", table_name="delivery_proofs")
    op.drop_table("delivery_proofs")
    op.drop_index("ix_delivery_verifications_order_id", table_name="delivery_verifications")
    op.drop_table("delivery_verifications")
    op.drop_index("ix_pickup_verifications_order_id", table_name="pickup_verifications")
    op.drop_table("pickup_verifications")
    for table, columns in {
        "rider_offers": ["accept_idempotency_key", "accepted_at", "closed_reason", "batch_number"],
        "rider_locations": ["client_sequence", "captured_at"],
        "payments": ["cod_remittance_status", "cod_collected_at", "cod_collected_by", "cod_collected_amount"],
        "orders": ["return_reason", "failure_reason", "cancellation_reason", "dispatch_batch", "dispatch_deadline_at"],
        "rider_profiles": ["location_sequence", "last_longitude", "last_latitude", "last_location_captured_at", "last_location_at", "vehicle_type"],
    }.items():
        for column in columns:
            op.drop_column(table, column)
