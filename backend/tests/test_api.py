"""End-to-end API tests covering every endpoint."""
from __future__ import annotations

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)
HEADERS = {"x-api-key": "test-key"}

SPEC_FIELDS = [
    "load_id", "origin", "destination", "pickup_datetime", "delivery_datetime",
    "equipment_type", "loadboard_rate", "notes", "weight", "commodity_type",
    "num_of_pieces", "miles", "dimensions",
]


def test_health_is_open():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_endpoints_require_api_key():
    assert client.get("/loads/search").status_code == 401
    assert client.get("/metrics/dashboard").status_code == 401
    assert client.post("/carriers/verify", json={"mc_number": "1"}).status_code == 401


def test_bad_api_key_rejected():
    r = client.get("/loads/search", headers={"x-api-key": "wrong"})
    assert r.status_code == 401


def test_search_returns_all_spec_fields():
    r = client.get("/loads/search", headers=HEADERS)
    assert r.status_code == 200
    data = r.json()
    assert len(data) >= 10
    for field in SPEC_FIELDS:
        assert field in data[0]


def test_search_filters_by_equipment():
    r = client.get("/loads/search", params={"equipment_type": "Reefer"}, headers=HEADERS)
    assert r.status_code == 200
    data = r.json()
    assert len(data) >= 1
    assert all("reefer" in d["equipment_type"].lower() for d in data)


def test_search_filters_by_origin():
    r = client.get("/loads/search", params={"origin": "Dallas"}, headers=HEADERS)
    assert r.status_code == 200
    assert all("dallas" in d["origin"].lower() for d in r.json())


def test_negotiate_accepts_offer_within_ceiling():
    loads = client.get("/loads/search", headers=HEADERS).json()
    load = loads[0]
    r = client.post(
        "/loads/negotiate",
        json={"load_id": load["load_id"], "carrier_offer": load["loadboard_rate"], "negotiation_round": 1},
        headers=HEADERS,
    )
    assert r.status_code == 200
    body = r.json()
    assert body["decision"] == "accept"
    assert body["agreed_rate"] == load["loadboard_rate"]


def test_negotiate_counters_then_rejects():
    loads = client.get("/loads/search", headers=HEADERS).json()
    load = loads[0]
    high_offer = load["loadboard_rate"] * 2

    counter = client.post(
        "/loads/negotiate",
        json={"load_id": load["load_id"], "carrier_offer": high_offer, "negotiation_round": 1},
        headers=HEADERS,
    ).json()
    assert counter["decision"] == "counter"
    assert counter["counter_offer"] is not None
    assert counter["counter_offer"] < high_offer

    final = client.post(
        "/loads/negotiate",
        json={"load_id": load["load_id"], "carrier_offer": high_offer, "negotiation_round": 3},
        headers=HEADERS,
    ).json()
    assert final["decision"] == "reject"


def test_negotiate_unknown_load_404():
    r = client.post(
        "/loads/negotiate",
        json={"load_id": "DOES-NOT-EXIST", "carrier_offer": 1000, "negotiation_round": 1},
        headers=HEADERS,
    )
    assert r.status_code == 404


def test_book_marks_unavailable_and_conflicts():
    load_id = "L-1009"  # isolated load not asserted on elsewhere
    booked = client.post(
        "/loads/book",
        json={"load_id": load_id, "mc_number": "123456", "agreed_rate": 1300},
        headers=HEADERS,
    )
    assert booked.status_code == 200
    assert booked.json()["booked"] is True

    conflict = client.post(
        "/loads/book",
        json={"load_id": load_id, "mc_number": "123456", "agreed_rate": 1300},
        headers=HEADERS,
    )
    assert conflict.status_code == 409

    available = client.get(
        "/loads/search", params={"load_id": load_id, "available_only": True}, headers=HEADERS
    ).json()
    assert available == []

    all_match = client.get(
        "/loads/search", params={"load_id": load_id, "available_only": False}, headers=HEADERS
    ).json()
    assert len(all_match) == 1 and all_match[0]["booked"] is True


def test_verify_eligible_and_ineligible_mock():
    eligible = client.post("/carriers/verify", json={"mc_number": "123456"}, headers=HEADERS)
    assert eligible.status_code == 200
    assert eligible.json()["eligible"] is True

    ineligible = client.post("/carriers/verify", json={"mc_number": "123459"}, headers=HEADERS)
    assert ineligible.json()["eligible"] is False


def test_verify_requires_identifier():
    r = client.post("/carriers/verify", json={}, headers=HEADERS)
    assert r.status_code == 400


def test_metrics_log_upserts_and_dashboard_aggregates():
    payload = {
        "call_id": "test-call-1",
        "mc_number": "123456",
        "load_id": "L-1001",
        "loadboard_rate": 1850,
        "negotiated_rate": 1900,
        "negotiation_rounds": 2,
        "sentiment": "Positive",
        "call_outcome": "Booked",
        "notes": "ok",
    }
    first = client.post("/metrics/log", json=payload, headers=HEADERS)
    assert first.status_code == 200
    assert first.json()["call_id"] == "test-call-1"

    payload["negotiated_rate"] = 1950
    updated = client.post("/metrics/log", json=payload, headers=HEADERS)
    assert updated.json()["negotiated_rate"] == 1950

    dash = client.get("/metrics/dashboard", headers=HEADERS).json()
    assert dash["total_calls"] >= 1
    assert dash["calls_booked"] >= 1
    assert dash["outcomes"].get("Booked", 0) >= 1
    assert dash["sentiment"].get("Positive", 0) >= 1
    assert any(c["call_id"] == "test-call-1" for c in dash["recent_calls"])


def test_dashboard_does_not_double_count_upserts():
    base = client.get("/metrics/dashboard", headers=HEADERS).json()["total_calls"]
    body = {"call_id": "dupe-call", "call_outcome": "Booked", "sentiment": "Neutral"}
    client.post("/metrics/log", json=body, headers=HEADERS)
    client.post("/metrics/log", json=body, headers=HEADERS)
    after = client.get("/metrics/dashboard", headers=HEADERS).json()["total_calls"]
    assert after == base + 1
