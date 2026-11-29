"""Idempotent demo inventory; run only after applying migrations."""

from sqlalchemy import select

from .db import SessionLocal
from .models import Campaign, Creative, Organization, Placement


def seed() -> str:
    with SessionLocal.begin() as db:
        placement = db.scalar(select(Placement).where(Placement.key == "demo-sidebar"))
        if placement is not None:
            print("Demo already seeded")
            return placement.key

        advertiser = Organization(name="CodeTea Demo Advertiser", kind="advertiser")
        publisher = Organization(name="CodeTea Demo Publisher", kind="publisher")
        db.add_all([advertiser, publisher])
        db.flush()
        placement = Placement(publisher_id=publisher.id, key="demo-sidebar", name="Demo Sidebar", category="technology")
        campaign = Campaign(advertiser_id=advertiser.id, name="Demo Campaign", category="technology", status="active")
        db.add_all([placement, campaign])
        db.flush()
        db.add(Creative(campaign_id=campaign.id, headline="CodeTea Ad Intelligence", body="A transparent, human-approved advertising prototype.", destination_url="https://example.com/", status="approved", weight=1))
    print("Seeded placement: demo-sidebar")
    return "demo-sidebar"


if __name__ == "__main__":
    seed()
