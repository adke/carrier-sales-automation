"""SQLAlchemy ORM models for the three application tables.

Tables
------
1. ``loads``                 - load board inventory (13 spec fields + booking state)
2. ``call_logs``             - one row per carrier call (dashboard data source)
3. ``carrier_verifications`` - FMCSA MC/DOT verification audit log
"""
from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import Boolean, DateTime, Float, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from .database import Base


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Load(Base):
    __tablename__ = "loads"

    # --- 13 fields required by the spec ---
    load_id: Mapped[str] = mapped_column(String, primary_key=True)
    origin: Mapped[str] = mapped_column(String, nullable=False)
    destination: Mapped[str] = mapped_column(String, nullable=False)
    pickup_datetime: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    delivery_datetime: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    equipment_type: Mapped[str] = mapped_column(String, nullable=False, index=True)
    loadboard_rate: Mapped[float] = mapped_column(Float, nullable=False)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    weight: Mapped[float] = mapped_column(Float, nullable=False)
    commodity_type: Mapped[str] = mapped_column(String, nullable=False)
    num_of_pieces: Mapped[int] = mapped_column(Integer, nullable=False)
    miles: Mapped[int] = mapped_column(Integer, nullable=False)
    dimensions: Mapped[str | None] = mapped_column(String, nullable=True)

    # --- internal operational columns (not part of the 13 spec fields) ---
    booked: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False, index=True)
    booked_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    booked_by_mc: Mapped[str | None] = mapped_column(String, nullable=True)
    agreed_rate: Mapped[float | None] = mapped_column(Float, nullable=True)


class CallLog(Base):
    __tablename__ = "call_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    call_id: Mapped[str] = mapped_column(String, unique=True, nullable=False, index=True)
    carrier_mc_number: Mapped[str | None] = mapped_column(String, nullable=True, index=True)
    carrier_name: Mapped[str | None] = mapped_column(String, nullable=True)
    load_id: Mapped[str | None] = mapped_column(String, nullable=True)
    loadboard_rate: Mapped[float | None] = mapped_column(Float, nullable=True)
    negotiated_rate: Mapped[float | None] = mapped_column(Float, nullable=True)
    negotiation_rounds: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    sentiment: Mapped[str | None] = mapped_column(String, nullable=True)
    call_outcome: Mapped[str | None] = mapped_column(String, nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=_utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, default=_utcnow, onupdate=_utcnow
    )


class CarrierVerification(Base):
    __tablename__ = "carrier_verifications"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    mc_number: Mapped[str | None] = mapped_column(String, nullable=True, index=True)
    dot_number: Mapped[str | None] = mapped_column(String, nullable=True)
    legal_name: Mapped[str | None] = mapped_column(String, nullable=True)
    eligible: Mapped[bool] = mapped_column(Boolean, nullable=False)
    allowed_to_operate: Mapped[str | None] = mapped_column(String, nullable=True)
    out_of_service: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    source: Mapped[str] = mapped_column(String, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=_utcnow)
