"""Load search, negotiation, and booking endpoints."""
from __future__ import annotations

from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from ..config import settings
from ..database import get_db
from ..models import Load
from ..schemas import (
    BookRequest,
    BookResponse,
    LoadOut,
    NegotiateRequest,
    NegotiateResponse,
)
from ..security import require_api_key
from ..services.negotiation import evaluate_offer

router = APIRouter(
    prefix="/loads",
    tags=["loads"],
    dependencies=[Depends(require_api_key)],
)


@router.get("/search", response_model=list[LoadOut])
def search_loads(
    db: Session = Depends(get_db),
    load_id: str | None = Query(default=None),
    origin: str | None = Query(default=None),
    destination: str | None = Query(default=None),
    equipment_type: str | None = Query(default=None),
    available_only: bool = Query(default=True),
    limit: int = Query(default=50, ge=1, le=200),
) -> list[Load]:
    query = db.query(Load)
    if load_id:
        query = query.filter(Load.load_id == load_id)
    if origin:
        query = query.filter(Load.origin.ilike(f"%{origin}%"))
    if destination:
        query = query.filter(Load.destination.ilike(f"%{destination}%"))
    if equipment_type:
        query = query.filter(Load.equipment_type.ilike(f"%{equipment_type}%"))
    if available_only:
        query = query.filter(Load.booked.is_(False))
    return query.order_by(Load.pickup_datetime).limit(limit).all()


@router.post("/negotiate", response_model=NegotiateResponse)
def negotiate(payload: NegotiateRequest, db: Session = Depends(get_db)) -> NegotiateResponse:
    load = db.get(Load, payload.load_id)
    if load is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Load not found")

    result = evaluate_offer(
        loadboard_rate=load.loadboard_rate,
        carrier_offer=payload.carrier_offer,
        negotiation_round=payload.negotiation_round,
        max_markup=settings.negotiation_max_markup,
        max_rounds=settings.negotiation_max_rounds,
    )
    return NegotiateResponse(
        decision=result.decision,
        load_id=load.load_id,
        loadboard_rate=result.loadboard_rate,
        carrier_offer=result.carrier_offer,
        negotiation_round=result.negotiation_round,
        max_rounds=result.max_rounds,
        counter_offer=result.counter_offer,
        agreed_rate=result.agreed_rate,
        message=result.message,
    )


@router.post("/book", response_model=BookResponse)
def book_load(payload: BookRequest, db: Session = Depends(get_db)) -> BookResponse:
    load = db.get(Load, payload.load_id)
    if load is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Load not found")
    if load.booked:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Load {load.load_id} is already booked.",
        )

    load.booked = True
    load.booked_at = datetime.now(timezone.utc)
    load.booked_by_mc = payload.mc_number
    load.agreed_rate = payload.agreed_rate
    db.commit()

    return BookResponse(
        success=True,
        load_id=load.load_id,
        booked=True,
        agreed_rate=load.agreed_rate,
        message=(
            f"Load {load.load_id} booked for MC {payload.mc_number} at "
            f"${payload.agreed_rate:,.2f}."
        ),
    )
