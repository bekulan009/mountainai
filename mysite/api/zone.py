from typing import List, Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from mysite.database.db import get_db
from mysite.database.models import HazardZone, HazardType, RiskLevel
from mysite.database.schema import HazardZoneSchema, HazardZoneCreateSchema
from mysite.api.crud_helpers import get_or_404, create_item, update_item, delete_item

zone_router = APIRouter(prefix="/zone", tags=["HazardZone"])


@zone_router.post("/", response_model=HazardZoneSchema)
async def create_zone(zone: HazardZoneCreateSchema, db: Session = Depends(get_db)):
    return create_item(db, HazardZone, zone)


@zone_router.get("/", response_model=List[HazardZoneSchema])
async def list_zones(
    hazard_type: Optional[HazardType] = Query(default=None),
    risk: Optional[RiskLevel] = Query(default=None),
    region_id: Optional[int] = Query(default=None),
    db: Session = Depends(get_db),
):
    query = db.query(HazardZone)
    if hazard_type:
        query = query.filter(HazardZone.hazard_type == hazard_type)
    if risk:
        query = query.filter(HazardZone.base_risk == risk)
    if region_id:
        query = query.filter(HazardZone.region_id == region_id)
    return query.all()


@zone_router.get("/map/geojson", response_model=dict)
async def zones_geojson(db: Session = Depends(get_db)):
    """Return hazard zones as GeoJSON FeatureCollection for map rendering."""
    zones = db.query(HazardZone).all()
    features = [
        {
            "type": "Feature",
            "geometry": {"type": "Point", "coordinates": [z.lon, z.lat]},
            "properties": {
                "id": z.id,
                "name": z.name,
                "hazard_type": z.hazard_type.value,
                "base_risk": z.base_risk.value,
                "radius_m": z.radius_m,
                "slope_deg": z.slope_deg,
                "elevation_m": z.elevation_m,
            },
        }
        for z in zones
    ]
    return {"type": "FeatureCollection", "features": features}


@zone_router.get("/{zone_id}", response_model=HazardZoneSchema)
async def detail_zone(zone_id: int, db: Session = Depends(get_db)):
    return get_or_404(db, HazardZone, zone_id, "HazardZone")


@zone_router.put("/{zone_id}", response_model=dict)
async def update_zone(zone_id: int, zone: HazardZoneCreateSchema, db: Session = Depends(get_db)):
    return update_item(db, HazardZone, zone_id, zone, "HazardZone")


@zone_router.delete("/{zone_id}", response_model=dict)
async def delete_zone(zone_id: int, db: Session = Depends(get_db)):
    return delete_item(db, HazardZone, zone_id, "HazardZone")
