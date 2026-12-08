from typing import List, Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from mysite.database.db import get_db
from mysite.database.models import IncidentHistory
from mysite.database.schema import IncidentSchema, IncidentCreateSchema
from mysite.api.crud_helpers import get_or_404, create_item, delete_item

incident_router = APIRouter(prefix="/incident", tags=["IncidentHistory"])


@incident_router.post("/", response_model=IncidentSchema)
async def create_incident(payload: IncidentCreateSchema, db: Session = Depends(get_db)):
    return create_item(db, IncidentHistory, payload)


@incident_router.get("/", response_model=List[IncidentSchema])
async def list_incidents(
    zone_id: Optional[int] = Query(default=None),
    db: Session = Depends(get_db),
):
    query = db.query(IncidentHistory)
    if zone_id is not None:
        query = query.filter(IncidentHistory.zone_id == zone_id)
    return query.order_by(IncidentHistory.occurred_at.desc()).all()


@incident_router.get("/{incident_id}", response_model=IncidentSchema)
async def detail_incident(incident_id: int, db: Session = Depends(get_db)):
    return get_or_404(db, IncidentHistory, incident_id, "IncidentHistory")


@incident_router.delete("/{incident_id}", response_model=dict)
async def delete_incident(incident_id: int, db: Session = Depends(get_db)):
    return delete_item(db, IncidentHistory, incident_id, "IncidentHistory")
