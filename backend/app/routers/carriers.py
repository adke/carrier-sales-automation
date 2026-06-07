"""Carrier verification endpoint (FMCSA proxy + audit log)."""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import CarrierVerification
from ..schemas import VerifyRequest, VerifyResponse
from ..security import require_api_key
from ..services.fmcsa import verify_carrier

router = APIRouter(
    prefix="/carriers",
    tags=["carriers"],
    dependencies=[Depends(require_api_key)],
)


@router.post("/verify", response_model=VerifyResponse)
async def verify(payload: VerifyRequest, db: Session = Depends(get_db)) -> VerifyResponse:
    if not payload.mc_number and not payload.dot_number:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Provide either an mc_number or a dot_number.",
        )

    result = await verify_carrier(payload.mc_number, payload.dot_number)

    record = CarrierVerification(
        mc_number=payload.mc_number,
        dot_number=result.get("dot_number"),
        legal_name=result.get("legal_name"),
        eligible=bool(result.get("eligible")),
        allowed_to_operate=result.get("allowed_to_operate"),
        out_of_service=result.get("out_of_service"),
        source=result.get("source", "unknown"),
    )
    db.add(record)
    db.commit()

    eligible = bool(result.get("eligible"))
    name = result.get("legal_name") or "this carrier"
    if result.get("source") == "fmcsa_error":
        message = "Could not reach the FMCSA service to verify this carrier."
    elif eligible:
        message = f"{name} is eligible and authorized to operate."
    else:
        message = f"{name} is not eligible to be booked (not authorized / out of service)."

    return VerifyResponse(
        eligible=eligible,
        mc_number=result.get("mc_number"),
        dot_number=result.get("dot_number"),
        legal_name=result.get("legal_name"),
        allowed_to_operate=result.get("allowed_to_operate"),
        out_of_service=result.get("out_of_service"),
        source=result.get("source", "unknown"),
        message=message,
    )
