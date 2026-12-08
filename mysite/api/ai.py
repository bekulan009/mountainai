from typing import Optional
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from mysite.database.db import get_db
from mysite.database.models import HazardZone, WeatherSnapshot, IncidentHistory, Alert, RiskLevel
from mysite.api.crud_helpers import get_or_404
from mysite.chain.risk_chain import generate_ai_assessment

ai_router = APIRouter(prefix="/ai", tags=["AI"])


class AIAnalyzeRequest(BaseModel):
    zone_id: int
    question: Optional[str] = None
    create_alert_if_high: bool = False


@ai_router.post("/analyze")
async def analyze_zone_risk(request: AIAnalyzeRequest, db: Session = Depends(get_db)):
    zone = get_or_404(db, HazardZone, request.zone_id, "HazardZone")
    latest_weather = (
        db.query(WeatherSnapshot)
        .filter(WeatherSnapshot.zone_id == zone.id)
        .order_by(WeatherSnapshot.recorded_at.desc())
        .first()
    )
    incident_count = db.query(IncidentHistory).filter(IncidentHistory.zone_id == zone.id).count()

    result = await generate_ai_assessment(zone, latest_weather, incident_count, request.question)

    if request.create_alert_if_high and result["risk_level"] in (RiskLevel.high.value, RiskLevel.critical.value):
        new_alert = Alert(
            zone_id=zone.id,
            risk_level=RiskLevel(result["risk_level"]),
            risk_score=result["risk_score"],
            title=f"{zone.name} — {result['risk_level'].upper()} коркунуч",
            message=result["analysis"],
            recommendation="ӨКМ эскертүүлөрүн эске алыңыз.",
            is_active=True,
        )
        db.add(new_alert)
        db.commit()
        db.refresh(new_alert)
        result["created_alert_id"] = new_alert.id

    return result
