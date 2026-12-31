"""Geo-matching: скоринг кандидатов и назначение подрядчика."""
from app import config
from app.services import geo


def resolve_source_hub(preference: str) -> str:
    if preference in ("bardar", "chisinau", "local_stock"):
        return preference
    return "local_stock"


def score_candidate(candidate: dict, distance_km: float, in_radius: bool, has_slot: bool) -> float:
    """Взвешенный балл по формуле из ТЗ."""
    sla = (candidate.get("sla_rating") or 0) / 5.0
    tier = 1.0 if candidate.get("tier") == "core" else 0.6

    zone_score = 1.0 if in_radius else max(0.0, 1.0 - distance_km / 100.0)
    travel_score = 1.0 if distance_km < 5 else (0.8 if distance_km < 15 else 0.5)
    zone_travel = 0.5 * zone_score + 0.5 * travel_score

    fee = candidate.get("callout_fee_mdl") or 0
    price_score = 1.0 if fee == 0 else max(0.0, 1.0 - fee / 500.0)
    slot_score = 1.0 if has_slot else 0.0
    price_calendar = 0.5 * price_score + 0.5 * slot_score

    history = candidate.get("history_score") or 0.0

    w = config.WEIGHTS
    score = (
        w["zone_travel"] * zone_travel
        + w["sla"] * sla
        + w["tier"] * tier
        + w["price_calendar"] * price_calendar
        + w["history"] * history
    )
    return round(score, 4)


def match_order(order: dict) -> dict:
    order_id = order.get("order_id", "")
    destination = order.get("destination", {})
    candidates = order.get("candidates", [])
    source_preference = order.get("source_preference", "auto")

    lat = destination.get("lat")
    lng = destination.get("lng")

    if lat is None or lng is None:
        return {
            "order_id": order_id,
            "status": "NEEDS_CLARIFICATION",
            "zone": None,
            "assignment": None,
            "warnings": ["адрес без координат — требуется уточнение точки выгрузки/монтажа"],
            "reasoning": "нет координат для геопривязки",
        }

    zone_id = geo.determine_zone(lat, lng)
    zone = {
        "zone_id": zone_id,
        "normalized_address": destination.get("raw_address", ""),
        "lat": lat,
        "lng": lng,
    }

    scored = []
    for c in candidates:
        if c.get("base_lat") is None or c.get("base_lng") is None:
            continue
        distance = geo.haversine_km(lat, lng, c["base_lat"], c["base_lng"])
        in_radius = distance <= (c.get("service_radius_km") or 0)
        has_slot = bool(c.get("available_slots"))
        s = score_candidate(c, distance, in_radius, has_slot)
        scored.append(
            {"candidate": c, "score": s, "distance": distance, "in_radius": in_radius, "has_slot": has_slot}
        )

    scored.sort(key=lambda x: x["score"], reverse=True)

    if not scored:
        return {
            "order_id": order_id,
            "status": "ESCALATED",
            "zone": zone,
            "assignment": None,
            "warnings": ["нет подрядчиков в реестре"],
            "reasoning": "нет кандидатов для назначения",
        }

    best = scored[0]
    if not best["in_radius"] or not best["has_slot"]:
        return {
            "order_id": order_id,
            "status": "ESCALATED",
            "zone": zone,
            "assignment": None,
            "warnings": ["нет свободного подрядчика в радиусе/временном окне"],
            "reasoning": "лучший кандидат вне радиуса или без свободных слотов",
        }

    c = best["candidate"]
    assignment = {
        "contractor_id": c.get("contractor_id"),
        "tier": c.get("tier"),
        "source_hub": resolve_source_hub(source_preference),
        "eta_minutes": geo.eta_minutes(best["distance"]),
        "distance_km": best["distance"],
        "delivery_surcharge_mdl": geo.surcharge_mdl(
            best["distance"], zone_id, c.get("callout_fee_mdl") or 0
        ),
    }

    return {
        "order_id": order_id,
        "status": "ASSIGNED",
        "zone": zone,
        "assignment": assignment,
        "warnings": [],
        "reasoning": f"лучший кандидат {c.get('contractor_id')} (score={best['score']})",
    }
