"""Initial advertisers, inventory, campaigns, creatives and aggregated-safe events.

Revision ID: 20261129_0001
Revises:
"""

from alembic import op
import sqlalchemy as sa

revision = "20261129_0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "organizations",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("name", sa.String(200), nullable=False),
        sa.Column("kind", sa.String(30), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_table(
        "placements",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("publisher_id", sa.String(36), sa.ForeignKey("organizations.id"), nullable=False),
        sa.Column("key", sa.String(100), nullable=False, unique=True),
        sa.Column("name", sa.String(200), nullable=False),
        sa.Column("category", sa.String(80), nullable=False),
        sa.Column("status", sa.String(20), nullable=False),
    )
    op.create_table(
        "campaigns",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("advertiser_id", sa.String(36), sa.ForeignKey("organizations.id"), nullable=False),
        sa.Column("name", sa.String(200), nullable=False),
        sa.Column("status", sa.String(20), nullable=False),
        sa.Column("category", sa.String(80), nullable=False),
        sa.Column("starts_at", sa.DateTime(timezone=True)),
        sa.Column("ends_at", sa.DateTime(timezone=True)),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_table(
        "creatives",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("campaign_id", sa.String(36), sa.ForeignKey("campaigns.id"), nullable=False),
        sa.Column("headline", sa.String(140), nullable=False),
        sa.Column("body", sa.Text(), nullable=False),
        sa.Column("image_url", sa.Text()),
        sa.Column("destination_url", sa.Text(), nullable=False),
        sa.Column("status", sa.String(20), nullable=False),
        sa.Column("weight", sa.Integer(), nullable=False),
    )
    op.create_table(
        "impressions",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("creative_id", sa.String(36), sa.ForeignKey("creatives.id"), nullable=False),
        sa.Column("placement_id", sa.String(36), sa.ForeignKey("placements.id"), nullable=False),
        sa.Column("occurred_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_impressions_creative_occurred", "impressions", ["creative_id", "occurred_at"])
    op.create_table(
        "clicks",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("impression_id", sa.String(36), sa.ForeignKey("impressions.id"), nullable=False),
        sa.Column("occurred_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("impression_id", name="uq_clicks_impression_id"),
    )


def downgrade() -> None:
    op.drop_table("clicks")
    op.drop_index("ix_impressions_creative_occurred", table_name="impressions")
    op.drop_table("impressions")
    op.drop_table("creatives")
    op.drop_table("campaigns")
    op.drop_table("placements")
    op.drop_table("organizations")
