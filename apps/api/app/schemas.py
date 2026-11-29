from pydantic import BaseModel


class AdCreative(BaseModel):
    id: str
    headline: str
    body: str
    image_url: str | None
    destination_url: str


class ServeResponse(BaseModel):
    impression_id: str
    creative: AdCreative
    impression_url: str
    click_url: str
    tracking_token: str


class ImpressionEvent(BaseModel):
    tracking_token: str


class EventReceipt(BaseModel):
    recorded: bool


class CampaignMetrics(BaseModel):
    campaign_id: str
    impressions: int
    clicks: int
    ctr: float
