"""Post-call logging webhook and dashboard aggregation."""
from __future__ import annotations

from collections import Counter

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..config import settings
from ..database import get_db
from ..models import CallLog, CarrierVerification, Load
from ..schemas import (
    CallLogOut,
    DashboardResponse,
    MetricsLogRequest,
    TimePoint,
)
from ..security import require_api_key

router = APIRouter(
    prefix="/metrics",
    tags=["metrics"],
    dependencies=[Depends(require_api_key)],
)


def _avg(values: list[float]) -> float | None:
    return round(sum(values) / len(values), 2) if values else None


@router.post("/log", response_model=CallLogOut)
def log_call(payload: MetricsLogRequest, db: Session = Depends(get_db)) -> CallLog:
    """Create or update (upsert) a call log keyed on ``call_id``."""
    record = db.query(CallLog).filter(CallLog.call_id == payload.call_id).first()
    if record is None:
        record = CallLog(call_id=payload.call_id)
        db.add(record)

    record.carrier_mc_number = payload.mc_number
    record.carrier_name = payload.carrier_name
    record.load_id = payload.load_id
    record.loadboard_rate = payload.loadboard_rate
    record.negotiated_rate = payload.negotiated_rate
    record.negotiation_rounds = payload.negotiation_rounds
    record.sentiment = payload.sentiment.value if payload.sentiment else None
    record.call_outcome = payload.call_outcome.value if payload.call_outcome else None
    record.notes = payload.notes

    db.commit()
    db.refresh(record)
    return record


@router.get("/dashboard", response_model=DashboardResponse)
def dashboard(db: Session = Depends(get_db)) -> DashboardResponse:
    calls = db.query(CallLog).all()
    loads = db.query(Load).all()
    verifications = db.query(CarrierVerification).all()

    total_calls = len(calls)
    calls_booked = sum(1 for c in calls if c.call_outcome == "Booked")
    booking_rate = round(calls_booked / total_calls, 4) if total_calls else 0.0

    loadboard_rates = [c.loadboard_rate for c in calls if c.loadboard_rate is not None]
    negotiated_rates = [c.negotiated_rate for c in calls if c.negotiated_rate is not None]
    deltas = [
        c.negotiated_rate - c.loadboard_rate
        for c in calls
        if c.negotiated_rate is not None and c.loadboard_rate is not None
    ]

    outcomes = Counter(c.call_outcome for c in calls if c.call_outcome)
    sentiment = Counter(c.sentiment for c in calls if c.sentiment)

    by_day: Counter[str] = Counter()
    for c in calls:
        by_day[c.created_at.date().isoformat()] += 1
    calls_over_time = [TimePoint(date=d, count=n) for d, n in sorted(by_day.items())]

    recent = (
        db.query(CallLog)
        .order_by(CallLog.created_at.desc())
        .limit(settings.recent_calls_limit)
        .all()
    )

    return DashboardResponse(
        total_calls=total_calls,
        calls_booked=calls_booked,
        booking_rate=booking_rate,
        total_loads=len(loads),
        available_loads=sum(1 for ld in loads if not ld.booked),
        loads_booked=sum(1 for ld in loads if ld.booked),
        avg_loadboard_rate=_avg(loadboard_rates),
        avg_negotiated_rate=_avg(negotiated_rates),
        avg_rate_delta=_avg(deltas),
        carriers_verified=len(verifications),
        eligible_carriers=sum(1 for v in verifications if v.eligible),
        outcomes=dict(outcomes),
        sentiment=dict(sentiment),
        calls_over_time=calls_over_time,
        recent_calls=[CallLogOut.model_validate(c) for c in recent],
    )
