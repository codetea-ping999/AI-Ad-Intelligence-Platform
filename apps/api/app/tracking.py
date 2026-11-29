"""Signed, expiring, tamper-resistant tracking claims; no visitor identifiers."""

import base64
import hashlib
import hmac
import json
import time
from uuid import uuid4

from .config import required

TOKEN_TTL_SECONDS = 24 * 60 * 60


class InvalidTrackingToken(ValueError):
    pass


def _base64_encode(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def _base64_decode(data: str) -> bytes:
    return base64.urlsafe_b64decode(data + "=" * (-len(data) % 4))


def issue_token(creative_id: str, placement_id: str) -> tuple[str, str]:
    impression_id = str(uuid4())
    payload = {"i": impression_id, "c": creative_id, "p": placement_id, "t": int(time.time())}
    encoded = _base64_encode(json.dumps(payload, separators=(",", ":")).encode())
    digest = hmac.new(required("AD_TRACKING_SECRET").encode(), encoded.encode(), hashlib.sha256).digest()
    return impression_id, f"{encoded}.{_base64_encode(digest)}"


def verify_token(token: str) -> dict[str, str]:
    try:
        if len(token) > 1024:
            raise ValueError("oversized token")
        encoded, signature = token.split(".", 1)
        expected = hmac.new(required("AD_TRACKING_SECRET").encode(), encoded.encode(), hashlib.sha256).digest()
        if not hmac.compare_digest(_base64_decode(signature), expected):
            raise ValueError("invalid signature")
        payload = json.loads(_base64_decode(encoded))
        timestamp = payload["t"]
        age = int(time.time()) - timestamp
        if not isinstance(timestamp, int) or age < -60 or age > TOKEN_TTL_SECONDS:
            raise ValueError("expired token")
        from uuid import UUID

        for name in ("i", "c", "p"):
            UUID(payload[name])
        return payload
    except (ValueError, TypeError, KeyError, json.JSONDecodeError) as exc:
        raise InvalidTrackingToken("Invalid or expired tracking token") from exc
