import os
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ.setdefault("AD_TRACKING_SECRET", "test-secret-that-is-long-enough-not-for-production")
os.environ.setdefault("AD_ADMIN_API_KEY", "test-admin-secret")

from app.db import Base, get_db  # noqa: E402
from app.main import app  # noqa: E402
from app.models import Campaign, Creative, Organization, Placement  # noqa: E402


@pytest.fixture
def seeded_client():
    test_engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(test_engine)
    with Session(test_engine) as db:
        advertiser = Organization(name="Test Advertiser", kind="advertiser")
        publisher = Organization(name="Test Publisher", kind="publisher")
        db.add_all([advertiser, publisher])
        db.flush()
        campaign = Campaign(advertiser_id=advertiser.id, name="Test", status="active", category="technology")
        placement = Placement(publisher_id=publisher.id, key="test-sidebar", name="Sidebar", status="active", category="technology")
        db.add_all([campaign, placement])
        db.flush()
        creative = Creative(campaign_id=campaign.id, headline="Hello", body="Safe test ad", destination_url="https://example.com/product", status="approved", weight=1)
        db.add(creative)
        db.commit()
        campaign_id, creative_id, placement_id = campaign.id, creative.id, placement.id

    def override_db():
        with Session(test_engine) as session:
            yield session

    app.dependency_overrides[get_db] = override_db
    try:
        with TestClient(app, follow_redirects=False) as client:
            yield client, test_engine, campaign_id, creative_id, placement_id
    finally:
        app.dependency_overrides.clear()
        test_engine.dispose()
