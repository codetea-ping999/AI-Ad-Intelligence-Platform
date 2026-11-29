import time
from datetime import datetime, timedelta, timezone

from sqlalchemy.orm import Session

from app.models import Campaign, Creative, Placement
from app.tracking import issue_token, verify_token, InvalidTrackingToken


def test_serve_track_and_metrics(seeded_client):
    client, _, campaign_id, _, _ = seeded_client
    served = client.get("/v1/serve", params={"placement_key": "test-sidebar"})
    assert served.status_code == 200
    result = served.json()
    assert result["creative"]["headline"] == "Hello"
    assert result["impression_url"] == "/v1/events/impression"

    assert client.post(result["impression_url"], json={"tracking_token": result["tracking_token"]}).json() == {"recorded": True}
    assert client.post(result["impression_url"], json={"tracking_token": result["tracking_token"]}).json() == {"recorded": False}
    redirect = client.get(result["click_url"])
    assert redirect.status_code == 302
    assert redirect.headers["location"] == "https://example.com/product"
    assert client.get(result["click_url"]).status_code == 302

    url = f"/v1/admin/campaigns/{campaign_id}/metrics"
    assert client.get(url).status_code == 401
    metrics = client.get(url, headers={"X-Admin-API-Key": "test-admin-secret"}).json()
    assert metrics == {"campaign_id": campaign_id, "impressions": 1, "clicks": 1, "ctr": 100.0}


def test_no_fill_for_missing_inactive_or_unapproved(seeded_client):
    client, engine, campaign_id, creative_id, placement_id = seeded_client
    assert client.get("/v1/serve", params={"placement_key": "missing"}).status_code == 204
    with Session(engine) as db:
        db.get(Creative, creative_id).status = "draft"
        db.commit()
    assert client.get("/v1/serve", params={"placement_key": "test-sidebar"}).status_code == 204
    with Session(engine) as db:
        db.get(Creative, creative_id).status = "approved"
        db.get(Campaign, campaign_id).status = "paused"
        db.commit()
    assert client.get("/v1/serve", params={"placement_key": "test-sidebar"}).status_code == 204
    with Session(engine) as db:
        db.get(Campaign, campaign_id).status = "active"
        db.get(Campaign, campaign_id).starts_at = datetime.now(timezone.utc) + timedelta(days=1)
        db.commit()
    assert client.get("/v1/serve", params={"placement_key": "test-sidebar"}).status_code == 204
    with Session(engine) as db:
        db.get(Campaign, campaign_id).starts_at = None
        db.get(Placement, placement_id).status = "paused"
        db.commit()
    assert client.get("/v1/serve", params={"placement_key": "test-sidebar"}).status_code == 204


def test_invalid_or_modified_token_is_rejected(seeded_client):
    client, _, _, _, _ = seeded_client
    response = client.post("/v1/events/impression", json={"tracking_token": "bad.token"})
    assert response.status_code == 400
    assert client.get("/v1/click/bad.token").status_code == 400
    token = client.get("/v1/serve", params={"placement_key": "test-sidebar"}).json()["tracking_token"]
    assert client.post("/v1/events/impression", json={"tracking_token": token + "x"}).status_code == 400


def test_click_before_beacon_only_counts_once(seeded_client):
    client, _, campaign_id, _, _ = seeded_client
    data = client.get("/v1/serve", params={"placement_key": "test-sidebar"}).json()
    assert client.get(data["click_url"]).status_code == 302
    assert client.post("/v1/events/impression", json={"tracking_token": data["tracking_token"]}).json() == {"recorded": False}
    metrics = client.get(f"/v1/admin/campaigns/{campaign_id}/metrics", headers={"X-Admin-API-Key": "test-admin-secret"}).json()
    assert metrics["impressions"] == metrics["clicks"] == 1


def test_tracking_token_expiry(monkeypatch):
    monkeypatch.setattr(time, "time", lambda: 1_000_000)
    _, token = issue_token("753d27a3-3336-42ee-8edf-8e0d999ab6ff", "7b83ecef-05c8-4bbb-a2b8-03eb1061ee59")
    assert verify_token(token)["t"] == 1_000_000
    monkeypatch.setattr(time, "time", lambda: 1_000_000 + 86401)
    try:
        verify_token(token)
        assert False, "Expired tracking token must be rejected"
    except InvalidTrackingToken:
        pass
