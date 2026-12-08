from typing import List, Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from mysite.database.db import get_db
from mysite.database.models import Alert
from mysite.database.schema import AlertSchema, AlertCreateSchema
from mysite.api.crud_helpers import get_or_404, create_item, delete_item

alert_router = APIRouter(prefix="/alert", tags=["Alert"])


@alert_router.post("/", response_model=AlertSchema)
async def create_alert(payload: AlertCreateSchema, db: Session = Depends(get_db)):
    return create_item(db, Alert, payload)


@alert_router.get("/", response_model=List[AlertSchema])
async def list_alerts(
    active_only: Optional[bool] = Query(default=None),
    zone_id: Optional[int] = Query(default=None),
    db: Session = Depends(get_db),
):
    query = db.query(Alert)
    if active_only is not None:
        query = query.filter(Alert.is_active == active_only)
    if zone_id is not None:
        query = query.filter(Alert.zone_id == zone_id)
    return query.order_by(Alert.created_at.desc()).all()


@alert_router.get("/{alert_id}", response_model=AlertSchema)
async def detail_alert(alert_id: int, db: Session = Depends(get_db)):
    return get_or_404(db, Alert, alert_id, "Alert")


@alert_router.delete("/{alert_id}", response_model=dict)
async def delete_alert(alert_id: int, db: Session = Depends(get_db)):
    return delete_item(db, Alert, alert_id, "Alert")
