from app.services import matching


def _candidate(cid, tier="core", sla=4.5, fee=0, lat=46.05, lng=28.83, slots=("09:00-12:00",)):
    return {
        "contractor_id": cid,
        "category": "florist",
        "tier": tier,
        "service_radius_km": 30,
        "base_lat": lat,
        "base_lng": lng,
        "sla_rating": sla,
        "available_slots": list(slots),
        "callout_fee_mdl": fee,
        "history_score": 0.0,
    }


def test_score_core_beats_reserve():
    core = _candidate("core", tier="core")
    reserve = _candidate("reserve", tier="reserve")
    assert matching.score_candidate(core, 5.0, True, True) > matching.score_candidate(reserve, 5.0, True, True)


def test_score_higher_sla():
    good = _candidate("good", sla=4.9)
    bad = _candidate("bad", sla=3.0)
    assert matching.score_candidate(good, 5.0, True, True) > matching.score_candidate(bad, 5.0, True, True)


def test_match_assigns_best():
    order = {
        "order_id": "o1",
        "destination": {"lat": 46.055, "lng": 28.830, "raw_address": "ул. Ленина, 91"},
        "candidates": [
            _candidate("c1", tier="core", sla=4.8, fee=0, lat=46.05, lng=28.83),
            _candidate("c2", tier="reserve", sla=4.0, fee=100, lat=46.2, lng=28.83),
        ],
    }
    r = matching.match_order(order)
    assert r["status"] == "ASSIGNED"
    assert r["assignment"]["contractor_id"] == "c1"


def test_match_escalates_when_empty():
    order = {"order_id": "o2", "destination": {"lat": 46.055, "lng": 28.830}, "candidates": []}
    r = matching.match_order(order)
    assert r["status"] == "ESCALATED"


def test_match_needs_clarification_without_coords():
    order = {"order_id": "o3", "destination": {"lat": None, "lng": None}, "candidates": []}
    r = matching.match_order(order)
    assert r["status"] == "NEEDS_CLARIFICATION"
