from pathlib import Path
import uvicorn
from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from mysite.database.db import engine, Base, SessionLocal
from mysite.database.seed import seed_initial_data
from mysite.admin.setup import setup_admin
from mysite.api import auth, user, region, zone, weather, incident, alert, report, ai

Base.metadata.create_all(bind=engine)

with SessionLocal() as db:
    seed_initial_data(db)

mountain_app = FastAPI(
    title="SafeMountain AI — Тоолордун коопсуздук системасы",
    description="API для мониторинга селей, оползней и лавин в горах Кыргызстана.",
    version="1.0.0",
)

setup_admin(mountain_app)

img_dir = Path(__file__).resolve().parent / "frontend" / "img"
if img_dir.exists():
    mountain_app.mount("/img", StaticFiles(directory=str(img_dir)), name="img")

mountain_app.include_router(auth.auth_router)
mountain_app.include_router(user.user_router)
mountain_app.include_router(region.region_router)
mountain_app.include_router(zone.zone_router)
mountain_app.include_router(weather.weather_router)
mountain_app.include_router(incident.incident_router)
mountain_app.include_router(alert.alert_router)
mountain_app.include_router(report.report_router)
mountain_app.include_router(ai.ai_router)


@mountain_app.get("/", tags=["Frontend"])
async def frontend():
    index_path = Path(__file__).resolve().parent / "frontend" / "index.html"
    return FileResponse(index_path)


@mountain_app.get("/health", tags=["Health"])
async def health():
    return {"service": "SafeMountain AI", "status": "ok", "docs": "/docs", "admin": "/admin"}


if __name__ == "__main__":
    uvicorn.run(mountain_app, host="127.0.0.1", port=8000)
