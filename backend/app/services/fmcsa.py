"""FMCSA QCMobile carrier verification client.

When ``MOCK_FMCSA`` is enabled (default) or no web key is configured, a
deterministic mock result is returned so the demo works without depending on the
external API (which is periodically unavailable). The mock rule: a carrier is
ineligible if the identifying number ends in ``9``.
"""
from __future__ import annotations

from typing import Any

import httpx

from ..config import settings

FMCSA_BASE_URL = "https://mobile.fmcsa.dot.gov/qc/services"
_TIMEOUT = httpx.Timeout(10.0)


def _digits(value: str | None) -> str:
    return "".join(ch for ch in (value or "") if ch.isdigit())


def _mock_verify(mc_number: str | None, dot_number: str | None) -> dict[str, Any]:
    ident = _digits(mc_number) or _digits(dot_number)
    eligible = bool(ident) and not ident.endswith("9")
    return {
        "eligible": eligible,
        "mc_number": mc_number,
        "dot_number": dot_number or (f"DOT{ident}" if ident else None),
        "legal_name": f"Mock Carrier {ident} LLC" if ident else "Unknown Carrier",
        "allowed_to_operate": "Y" if eligible else "N",
        "out_of_service": (not eligible) if ident else None,
        "source": "mock",
    }


def _parse_carrier(data: dict[str, Any]) -> dict[str, Any] | None:
    content = data.get("content")
    if isinstance(content, list) and content:
        first = content[0]
        return first.get("carrier") if isinstance(first, dict) else None
    if isinstance(content, dict):
        return content.get("carrier", content)
    return None


async def verify_carrier(mc_number: str | None, dot_number: str | None) -> dict[str, Any]:
    if settings.mock_fmcsa or not settings.fmcsa_webkey:
        return _mock_verify(mc_number, dot_number)

    if mc_number:
        url = f"{FMCSA_BASE_URL}/carriers/docket-number/{_digits(mc_number)}"
    elif dot_number:
        url = f"{FMCSA_BASE_URL}/carriers/{_digits(dot_number)}"
    else:
        return {
            "eligible": False,
            "mc_number": mc_number,
            "dot_number": dot_number,
            "legal_name": None,
            "allowed_to_operate": None,
            "out_of_service": None,
            "source": "fmcsa_error",
        }

    try:
        async with httpx.AsyncClient(timeout=_TIMEOUT) as client:
            resp = await client.get(url, params={"webKey": settings.fmcsa_webkey})
            resp.raise_for_status()
            carrier = _parse_carrier(resp.json())
    except (httpx.HTTPError, ValueError):
        return {
            "eligible": False,
            "mc_number": mc_number,
            "dot_number": dot_number,
            "legal_name": None,
            "allowed_to_operate": None,
            "out_of_service": None,
            "source": "fmcsa_error",
        }

    if not carrier:
        return {
            "eligible": False,
            "mc_number": mc_number,
            "dot_number": dot_number,
            "legal_name": None,
            "allowed_to_operate": None,
            "out_of_service": None,
            "source": "fmcsa",
        }

    allowed = carrier.get("allowedToOperate")
    out_of_service = bool(carrier.get("oosDate"))
    eligible = (allowed == "Y") and not out_of_service
    return {
        "eligible": eligible,
        "mc_number": mc_number,
        "dot_number": str(carrier.get("dotNumber")) if carrier.get("dotNumber") else dot_number,
        "legal_name": carrier.get("legalName") or carrier.get("dbaName"),
        "allowed_to_operate": allowed,
        "out_of_service": out_of_service,
        "source": "fmcsa",
    }
