from typing import List, Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from mysite.database.db import get_db
from mysite.database.models import WeatherSnapshot
from mysite.database.schema import WeatherSchema, WeatherCreateSchema
from mysite.api.crud_helpers import get_or_404, create_item, delete_item

weather_router = APIRouter(prefix="/weather", tags=["Weather"])


@weather_router.post("/", response_model=WeatherSchema)
async def create_weather(payload: WeatherCreateSchema, db: Session = Depends(get_db)):
    return create_item(db, WeatherSnapshot, payload)


@weather_router.get("/", response_model=List[WeatherSchema])
async def list_weather(
    zone_id: Optional[int] = Query(default=None),
    db: Session = Depends(get_db),
):
    query = db.query(WeatherSnapshot)
    if zone_id is not None:
        query = query.filter(WeatherSnapshot.zone_id == zone_id)
    return query.order_by(WeatherSnapshot.recorded_at.desc()).all()


@weather_router.get("/{weather_id}", response_model=WeatherSchema)
async def detail_weather(weather_id: int, db: Session = Depends(get_db)):
    return get_or_404(db, WeatherSnapshot, weather_id, "WeatherSnapshot")


@weather_router.delete("/{weather_id}", response_model=dict)
async def delete_weather(weather_id: int, db: Session = Depends(get_db)):
    return delete_item(db, WeatherSnapshot, weather_id, "WeatherSnapshot")
