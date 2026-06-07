"""API-key authentication dependency.

Every business endpoint depends on :func:`require_api_key`, which compares the
``x-api-key`` request header against the configured secret using a constant-time
comparison to avoid timing attacks.
"""
from __future__ import annotations

import secrets

from fastapi import Header, HTTPException, status

from .config import settings


def require_api_key(x_api_key: str | None = Header(default=None, alias="x-api-key")) -> bool:
    if not x_api_key or not secrets.compare_digest(x_api_key, settings.api_key):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing API key. Provide a valid 'x-api-key' header.",
        )
    return True
