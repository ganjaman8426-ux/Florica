"""FastAPI-приложение агента географ/логист."""
from fastapi import FastAPI

from app import config, schemas
from app.services import geo, matching

app = FastAPI(title="Geographer / Logistics Agent", version="0.1.0")


@app.get("/zones")
async def zones():
    return config.ZONES


@app.post("/geo/distance", response_model=schemas.DistanceResult)
async def distance(points: tuple[schemas.Point, schemas.Point]):
    a, b = points
    return schemas.DistanceResult(distance_km=geo.haversine_km(a.lat, a.lng, b.lat, b.lng))


@app.post("/geo/zone", response_model=schemas.ZoneResult)
async def zone(point: schemas.Point):
    zone_id = geo.determine_zone(point.lat, point.lng)
    d = geo.haversine_km(config.CHADYR_LUNGA[0], config.CHADYR_LUNGA[1], point.lat, point.lng)
    return schemas.ZoneResult(zone_id=zone_id, distance_km=d)


@app.post("/match", response_model=schemas.MatchResult)
async def match(req: schemas.OrderRequest):
    result = matching.match_order(req.model_dump())
    return schemas.MatchResult(
        order_id=result["order_id"],
        status=result["status"],
        zone=schemas.Zone(**result["zone"]) if result.get("zone") else None,
        assignment=schemas.Assignment(**result["assignment"]) if result.get("assignment") else None,
        warnings=result.get("warnings", []),
        reasoning=result.get("reasoning", ""),
    )
