"""Database seeding.

``seed_loads`` populates the load board (idempotent: only runs when empty).
``seed_sample_calls`` is opt-in demo data for the dashboard.

Usage::

    python -m app.seed            # seed loads if empty
    python -m app.seed --force    # wipe + reseed loads
    python -m app.seed --calls    # also insert sample call logs + verifications
"""
from __future__ import annotations

import sys
from datetime import datetime, timedelta, timezone

from sqlalchemy.orm import Session

from .database import Base, SessionLocal, engine
from .models import CallLog, CarrierVerification, Load


def _dt(days: int, hour: int = 8) -> datetime:
    base = datetime.now(timezone.utc) + timedelta(days=days)
    return base.replace(hour=hour, minute=0, second=0, microsecond=0)


LOAD_SEED: list[dict] = [
    dict(load_id="L-1001", origin="Dallas, TX", destination="Atlanta, GA",
         pickup_datetime=_dt(1), delivery_datetime=_dt(2, 16), equipment_type="Dry Van",
         loadboard_rate=1850.0, notes="Drop and hook. Detention pay after 2 hrs.",
         weight=18000.0, commodity_type="Consumer Goods", num_of_pieces=22, miles=781,
         dimensions="48x40x60 in"),
    dict(load_id="L-1002", origin="Los Angeles, CA", destination="Phoenix, AZ",
         pickup_datetime=_dt(1, 6), delivery_datetime=_dt(1, 20), equipment_type="Reefer",
         loadboard_rate=950.0, notes="Keep at 34F. Fresh produce, time sensitive.",
         weight=42000.0, commodity_type="Produce", num_of_pieces=26, miles=372,
         dimensions="48x40x48 in"),
    dict(load_id="L-1003", origin="Chicago, IL", destination="Houston, TX",
         pickup_datetime=_dt(2), delivery_datetime=_dt(3, 18), equipment_type="Flatbed",
         loadboard_rate=2450.0, notes="Tarps required. Steel coils.",
         weight=46000.0, commodity_type="Steel Coils", num_of_pieces=8, miles=1083,
         dimensions="96x48x36 in"),
    dict(load_id="L-1004", origin="Seattle, WA", destination="Denver, CO",
         pickup_datetime=_dt(2, 7), delivery_datetime=_dt(4, 12), equipment_type="Dry Van",
         loadboard_rate=2100.0, notes="No touch freight.",
         weight=24000.0, commodity_type="Electronics", num_of_pieces=40, miles=1316,
         dimensions="48x40x52 in"),
    dict(load_id="L-1005", origin="Miami, FL", destination="Charlotte, NC",
         pickup_datetime=_dt(1, 9), delivery_datetime=_dt(2, 15), equipment_type="Reefer",
         loadboard_rate=1500.0, notes="Frozen seafood. Maintain -10F.",
         weight=38000.0, commodity_type="Frozen Foods", num_of_pieces=30, miles=730,
         dimensions="48x40x50 in"),
    dict(load_id="L-1006", origin="Newark, NJ", destination="Boston, MA",
         pickup_datetime=_dt(1, 10), delivery_datetime=_dt(1, 18), equipment_type="Dry Van",
         loadboard_rate=780.0, notes="Liftgate needed at delivery.",
         weight=12000.0, commodity_type="Retail", num_of_pieces=16, miles=225,
         dimensions="48x40x45 in"),
    dict(load_id="L-1007", origin="Kansas City, MO", destination="Minneapolis, MN",
         pickup_datetime=_dt(3), delivery_datetime=_dt(4, 14), equipment_type="Flatbed",
         loadboard_rate=1320.0, notes="Lumber. Straps provided.",
         weight=44000.0, commodity_type="Lumber", num_of_pieces=12, miles=441,
         dimensions="240x48x48 in"),
    dict(load_id="L-1008", origin="Atlanta, GA", destination="Orlando, FL",
         pickup_datetime=_dt(2, 6), delivery_datetime=_dt(2, 20), equipment_type="Reefer",
         loadboard_rate=1100.0, notes="Dairy products. 38F.",
         weight=40000.0, commodity_type="Dairy", num_of_pieces=24, miles=438,
         dimensions="48x40x48 in"),
    dict(load_id="L-1009", origin="Detroit, MI", destination="Nashville, TN",
         pickup_datetime=_dt(2, 8), delivery_datetime=_dt(3, 16), equipment_type="Power Only",
         loadboard_rate=1250.0, notes="Pre-loaded trailer. Just need a tractor.",
         weight=30000.0, commodity_type="Auto Parts", num_of_pieces=50, miles=534,
         dimensions="N/A"),
    dict(load_id="L-1010", origin="Portland, OR", destination="Salt Lake City, UT",
         pickup_datetime=_dt(3, 7), delivery_datetime=_dt(4, 19), equipment_type="Dry Van",
         loadboard_rate=1700.0, notes="Palletized. Appointment required.",
         weight=26000.0, commodity_type="Paper Goods", num_of_pieces=28, miles=767,
         dimensions="48x40x55 in"),
    dict(load_id="L-1011", origin="San Antonio, TX", destination="Memphis, TN",
         pickup_datetime=_dt(2, 5), delivery_datetime=_dt(3, 22), equipment_type="Step Deck",
         loadboard_rate=2050.0, notes="Oversized machinery. Permits handled by shipper.",
         weight=43000.0, commodity_type="Machinery", num_of_pieces=3, miles=646,
         dimensions="300x102x120 in"),
    dict(load_id="L-1012", origin="Denver, CO", destination="Las Vegas, NV",
         pickup_datetime=_dt(4), delivery_datetime=_dt(5, 15), equipment_type="Flatbed",
         loadboard_rate=1600.0, notes="Construction materials. Tarps required.",
         weight=45000.0, commodity_type="Building Materials", num_of_pieces=18, miles=748,
         dimensions="120x48x60 in"),
    dict(load_id="L-1013", origin="Columbus, OH", destination="Pittsburgh, PA",
         pickup_datetime=_dt(1, 11), delivery_datetime=_dt(2, 9), equipment_type="Dry Van",
         loadboard_rate=820.0, notes="Quick turn. Live load.",
         weight=15000.0, commodity_type="Packaged Foods", num_of_pieces=20, miles=185,
         dimensions="48x40x44 in"),
    dict(load_id="L-1014", origin="Sacramento, CA", destination="Portland, OR",
         pickup_datetime=_dt(3, 6), delivery_datetime=_dt(4, 18), equipment_type="Reefer",
         loadboard_rate=1900.0, notes="Wine shipment. 55F. Handle with care.",
         weight=36000.0, commodity_type="Beverages", num_of_pieces=32, miles=579,
         dimensions="48x40x48 in"),
]


def seed_loads(db: Session, force: bool = False) -> int:
    if force:
        db.query(Load).delete()
        db.commit()
    if db.query(Load).count() > 0:
        return 0
    db.add_all([Load(**row) for row in LOAD_SEED])
    db.commit()
    return len(LOAD_SEED)


SAMPLE_CALLS: list[dict] = [
    dict(call_id="demo-001", carrier_mc_number="123456", carrier_name="Mock Carrier 123456 LLC",
         load_id="L-1001", loadboard_rate=1850.0, negotiated_rate=1920.0, negotiation_rounds=2,
         sentiment="Positive", call_outcome="Booked",
         notes="Carrier accepted counter on second round.", days_ago=0),
    dict(call_id="demo-002", carrier_mc_number="234561", carrier_name="Mock Carrier 234561 LLC",
         load_id="L-1002", loadboard_rate=950.0, negotiated_rate=980.0, negotiation_rounds=1,
         sentiment="Positive", call_outcome="Booked",
         notes="Smooth booking, agreed quickly.", days_ago=1),
    dict(call_id="demo-003", carrier_mc_number="345672", carrier_name="Mock Carrier 345672 LLC",
         load_id="L-1003", loadboard_rate=2450.0, negotiated_rate=None, negotiation_rounds=3,
         sentiment="Frustrated", call_outcome="Negotiation Failed",
         notes="Wanted $2900, above ceiling.", days_ago=1),
    dict(call_id="demo-004", carrier_mc_number="456789", carrier_name="Mock Carrier 456789 LLC",
         load_id=None, loadboard_rate=None, negotiated_rate=None, negotiation_rounds=0,
         sentiment="Negative", call_outcome="Not Eligible",
         notes="MC not authorized to operate.", days_ago=2),
    dict(call_id="demo-005", carrier_mc_number="567812", carrier_name="Mock Carrier 567812 LLC",
         load_id="L-1005", loadboard_rate=1500.0, negotiated_rate=1560.0, negotiation_rounds=2,
         sentiment="Neutral", call_outcome="Booked",
         notes="Reefer load, agreed on second counter.", days_ago=2),
    dict(call_id="demo-006", carrier_mc_number="678123", carrier_name="Mock Carrier 678123 LLC",
         load_id="L-1006", loadboard_rate=780.0, negotiated_rate=800.0, negotiation_rounds=1,
         sentiment="Positive", call_outcome="Transferred",
         notes="Agreed, transferred to sales rep.", days_ago=3),
    dict(call_id="demo-007", carrier_mc_number="789234", carrier_name="Mock Carrier 789234 LLC",
         load_id=None, loadboard_rate=None, negotiated_rate=None, negotiation_rounds=0,
         sentiment="Neutral", call_outcome="No Loads Found",
         notes="No reefer loads on requested lane.", days_ago=4),
    dict(call_id="demo-008", carrier_mc_number="891345", carrier_name="Mock Carrier 891345 LLC",
         load_id="L-1011", loadboard_rate=2050.0, negotiated_rate=None, negotiation_rounds=1,
         sentiment="Frustrated", call_outcome="Abandoned",
         notes="Hung up during negotiation.", days_ago=5),
    dict(call_id="demo-009", carrier_mc_number="912456", carrier_name="Mock Carrier 912456 LLC",
         load_id="L-1010", loadboard_rate=1700.0, negotiated_rate=1750.0, negotiation_rounds=2,
         sentiment="Positive", call_outcome="Booked",
         notes="Repeat carrier, easy deal.", days_ago=6),
    dict(call_id="demo-010", carrier_mc_number="102938", carrier_name="Mock Carrier 102938 LLC",
         load_id="L-1012", loadboard_rate=1600.0, negotiated_rate=1660.0, negotiation_rounds=3,
         sentiment="Neutral", call_outcome="Booked",
         notes="Took all three rounds to close.", days_ago=6),
]


def seed_sample_calls(db: Session, force: bool = False) -> int:
    if force:
        db.query(CallLog).delete()
        db.query(CarrierVerification).delete()
        db.commit()
    if db.query(CallLog).count() > 0:
        return 0
    for row in SAMPLE_CALLS:
        data = dict(row)
        days_ago = data.pop("days_ago", 0)
        created = datetime.now(timezone.utc) - timedelta(days=days_ago, hours=2)
        call = CallLog(**data)
        call.created_at = created
        call.updated_at = created
        db.add(call)
        db.add(
            CarrierVerification(
                mc_number=data["carrier_mc_number"],
                dot_number=f"DOT{data['carrier_mc_number']}",
                legal_name=data["carrier_name"],
                eligible=data["call_outcome"] != "Not Eligible",
                allowed_to_operate="N" if data["call_outcome"] == "Not Eligible" else "Y",
                out_of_service=data["call_outcome"] == "Not Eligible",
                source="mock",
            )
        )
    db.commit()
    return len(SAMPLE_CALLS)


def main() -> None:
    Base.metadata.create_all(bind=engine)
    force = "--force" in sys.argv
    with_calls = "--calls" in sys.argv
    db = SessionLocal()
    try:
        n_loads = seed_loads(db, force=force)
        print(f"Seeded {n_loads} loads." if n_loads else "Loads already present; skipped.")
        if with_calls:
            n_calls = seed_sample_calls(db, force=force)
            print(f"Seeded {n_calls} sample calls." if n_calls else "Calls already present; skipped.")
    finally:
        db.close()


if __name__ == "__main__":
    main()
