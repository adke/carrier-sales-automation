"""Pydantic request/response schemas and shared enums."""
from __future__ import annotations

from datetime import datetime
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field


class EquipmentType(str, Enum):
    flatbed = "Flatbed"
    reefer = "Reefer"
    dry_van = "Dry Van"
    power_only = "Power Only"
    step_deck = "Step Deck"


class Sentiment(str, Enum):
    positive = "Positive"
    neutral = "Neutral"
    frustrated = "Frustrated"
    negative = "Negative"


class CallOutcome(str, Enum):
    booked = "Booked"
    negotiation_failed = "Negotiation Failed"
    not_eligible = "Not Eligible"
    no_loads_found = "No Loads Found"
    transferred = "Transferred"
    abandoned = "Abandoned"


# --------------------------------------------------------------------------- #
# Loads
# --------------------------------------------------------------------------- #
class LoadOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    load_id: str
    origin: str
    destination: str
    pickup_datetime: datetime
    delivery_datetime: datetime
    equipment_type: str
    loadboard_rate: float
    notes: str | None = None
    weight: float
    commodity_type: str
    num_of_pieces: int
    miles: int
    dimensions: str | None = None
    booked: bool
    booked_at: datetime | None = None
    booked_by_mc: str | None = None
    agreed_rate: float | None = None


class NegotiateRequest(BaseModel):
    load_id: str
    carrier_offer: float = Field(gt=0, description="Carrier's proposed rate in USD")
    negotiation_round: int = Field(default=1, ge=1, description="1-based round counter")


class NegotiateResponse(BaseModel):
    decision: str  # accept | counter | reject
    load_id: str
    loadboard_rate: float
    carrier_offer: float
    negotiation_round: int
    max_rounds: int
    counter_offer: float | None = None
    agreed_rate: float | None = None
    message: str


class BookRequest(BaseModel):
    load_id: str
    mc_number: str
    agreed_rate: float = Field(gt=0)


class BookResponse(BaseModel):
    success: bool
    load_id: str
    booked: bool
    agreed_rate: float | None = None
    message: str


# --------------------------------------------------------------------------- #
# Carriers
# --------------------------------------------------------------------------- #
class VerifyRequest(BaseModel):
    mc_number: str | None = None
    dot_number: str | None = None


class VerifyResponse(BaseModel):
    eligible: bool
    mc_number: str | None = None
    dot_number: str | None = None
    legal_name: str | None = None
    allowed_to_operate: str | None = None
    out_of_service: bool | None = None
    source: str
    message: str


# --------------------------------------------------------------------------- #
# Metrics
# --------------------------------------------------------------------------- #
class MetricsLogRequest(BaseModel):
    call_id: str
    mc_number: str | None = None
    carrier_name: str | None = None
    load_id: str | None = None
    loadboard_rate: float | None = None
    negotiated_rate: float | None = None
    negotiation_rounds: int = 0
    sentiment: Sentiment | None = None
    call_outcome: CallOutcome | None = None
    notes: str | None = None


class CallLogOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    call_id: str
    carrier_mc_number: str | None = None
    carrier_name: str | None = None
    load_id: str | None = None
    loadboard_rate: float | None = None
    negotiated_rate: float | None = None
    negotiation_rounds: int
    sentiment: str | None = None
    call_outcome: str | None = None
    notes: str | None = None
    created_at: datetime
    updated_at: datetime


class TimePoint(BaseModel):
    date: str
    count: int


class DashboardResponse(BaseModel):
    total_calls: int
    calls_booked: int
    booking_rate: float
    total_loads: int
    available_loads: int
    loads_booked: int
    avg_loadboard_rate: float | None = None
    avg_negotiated_rate: float | None = None
    avg_rate_delta: float | None = None
    carriers_verified: int
    eligible_carriers: int
    outcomes: dict[str, int]
    sentiment: dict[str, int]
    calls_over_time: list[TimePoint]
    recent_calls: list[CallLogOut]
