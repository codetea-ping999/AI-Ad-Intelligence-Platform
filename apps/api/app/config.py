"""Environment-based settings. No secrets are stored in the repository."""

import os


def required(name: str) -> str:
    value = os.environ.get(name)
    if not value:
        raise RuntimeError(f"{name} must be set")
    return value


def allowed_origins() -> list[str]:
    raw = os.environ.get("AD_ALLOWED_ORIGINS", "http://localhost:3000")
    return [origin.strip() for origin in raw.split(",") if origin.strip()]
