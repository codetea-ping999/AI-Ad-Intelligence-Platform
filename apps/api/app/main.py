"""Read-only ad selection and privacy-minimal tracking API.

MVP limitations: no billing, targeting by user, advertiser self-service, or
automated budget changes. Administrative writes are performed by the seed CLI.
"""

import random
import secrets
from datetime import datetime, timezone
from urllib.parse import urlsplit

from fastapi import Depends, FastAPI, Header, HTTPException, Query, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from .config import allowed_origins, required
from .db import get_db
from .models import Campaign, Click, Creative, Impression, Placement
from .schemas import AdCreative, CampaignMetrics, EventReceipt, ImpressionEvent, ServeResponse
from .tracking import InvalidTrackingToken, issue_token, verify_token

app = FastAPI(title="CodeTea Ad Intelligence API", version="0.1.0")
app.add_middleware(CORSMiddleware, allow_origins=allowed_origins(), allow_methods=["GET", "POST"], allow_headers=["Content-Type", "X-Admin-API-Key"])


def _enabled_at(campaign: Campaign, now: datetime) -> bool:
    def aware(value: datetime | None) -> datetime | None:
        if value is None:
            return None
        return value if value.tzinfo else value.replace(tzinfo=timezone.utc)

    starts, ends = aware(campaign.starts_at), aware(campaign.ends_at)
    return campaign.status == "active" and (starts is None or starts <= now) and (ends is None or now < ends)


def _verified_claim(token: str) -> dict:
    try:
        return verify_token(token)
    except InvalidTrackingToken as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


def _store_impression(db: Session, claims: dict) -> bool:
    if db.get(Impression, claims["i"]) is not None:
        return False
    db.add(Impression(id=claims["i"], creative_id=claims["c"], placement_id=claims["p"]))
    try:
        db.commit()
        return True
    except IntegrityError:
        db.rollback()
        # The same signed event might have reached another worker first.
        if db.get(Impression, claims["i"]) is not None:
            return False
        raise


@app.get("/healthz", tags=["health"])
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/v1/serve", response_model=ServeResponse, responses={204: {"description": "No eligible ad"}}, tags=["delivery"])
def serve(placement_key: str = Query(min_length=1, max_length=100), db: Session = Depends(get_db)):
    placement = db.scalar(select(Placement).where(Placement.key == placement_key, Placement.status == "active"))
    if placement is None:
        return Response(status_code=204)

    rows = db.execute(
        select(Creative, Campaign)
        .join(Campaign, Creative.campaign_id == Campaign.id)
        .where(Creative.status == "approved", Creative.weight > 0, Campaign.category == placement.category)
    ).all()
    now = datetime.now(timezone.utc)
    eligible = [creative for creative, campaign in rows if _enabled_at(campaign, now)]
    if not eligible:
        return Response(status_code=204)
    creative = random.choices(eligible, weights=[item.weight for item in eligible], k=1)[0]
    impression_id, token = issue_token(creative.id, placement.id)
    return ServeResponse(
        impression_id=impression_id,
        creative=AdCreative(id=creative.id, headline=creative.headline, body=creative.body, image_url=creative.image_url, destination_url=creative.destination_url),
        impression_url="/v1/events/impression",
        click_url=f"/v1/click/{token}",
        tracking_token=token,
    )


@app.post("/v1/events/impression", response_model=EventReceipt, tags=["tracking"])
def record_impression(event: ImpressionEvent, db: Session = Depends(get_db)):
    claims = _verified_claim(event.tracking_token)
    # Reject signed but orphaned claims when data was removed.
    if db.get(Creative, claims["c"]) is None or db.get(Placement, claims["p"]) is None:
        raise HTTPException(status_code=404, detail="Ad or placement not found")
    return EventReceipt(recorded=_store_impression(db, claims))


@app.get("/v1/click/{tracking_token}", tags=["tracking"])
def record_click(tracking_token: str, db: Session = Depends(get_db)):
    claims = _verified_claim(tracking_token)
    creative = db.get(Creative, claims["c"])
    if creative is None or db.get(Placement, claims["p"]) is None:
        raise HTTPException(status_code=404, detail="Ad or placement not found")
    target = urlsplit(creative.destination_url)
    if target.scheme not in ("http", "https") or not target.netloc or target.username or target.password:
        raise HTTPException(status_code=422, detail="Invalid destination URL")

    _store_impression(db, claims)  # A click can arrive before the visibility beacon.
    exists = db.scalar(select(Click.id).where(Click.impression_id == claims["i"]))
    if exists is None:
        db.add(Click(impression_id=claims["i"]))
        try:
            db.commit()
        except IntegrityError:
            db.rollback()
    response = RedirectResponse(creative.destination_url, status_code=302)
    response.headers["Referrer-Policy"] = "no-referrer"
    response.headers["Cache-Control"] = "no-store"
    return response


def require_admin(x_admin_api_key: str | None = Header(default=None)) -> None:
    correct_key = required("AD_ADMIN_API_KEY")
    if not x_admin_api_key or not secrets.compare_digest(x_admin_api_key, correct_key):
        raise HTTPException(status_code=401, detail="Unauthorized")


@app.get("/v1/admin/campaigns/{campaign_id}/metrics", response_model=CampaignMetrics, tags=["admin"], dependencies=[Depends(require_admin)])
def campaign_metrics(campaign_id: str, db: Session = Depends(get_db)):
    if db.get(Campaign, campaign_id) is None:
        raise HTTPException(status_code=404, detail="Campaign not found")
    impressions = db.scalar(select(func.count(Impression.id)).join(Creative, Impression.creative_id == Creative.id).where(Creative.campaign_id == campaign_id)) or 0
    clicks = db.scalar(select(func.count(Click.id)).join(Impression, Click.impression_id == Impression.id).join(Creative, Impression.creative_id == Creative.id).where(Creative.campaign_id == campaign_id)) or 0
    return CampaignMetrics(campaign_id=campaign_id, impressions=impressions, clicks=clicks, ctr=round(clicks / impressions * 100, 4) if impressions else 0.0)
