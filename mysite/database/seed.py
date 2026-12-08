from sqlalchemy.orm import Session
from mysite.database.models import (
    Region, HazardZone, WeatherSnapshot, IncidentHistory, Alert,
    HazardType, RiskLevel
)


def seed_initial_data(db: Session):
    """Populate initial Kyrgyzstan mountain hazard zones if database is empty."""
    if db.query(Region).first():
        return

    regions = [
        Region(name="Ала-Арча", oblast="Чүй", center_lat=42.5625, center_lon=74.4833, elevation_m=2100),
        Region(name="Боом капчыгайы", oblast="Чүй / Ысык-Көл", center_lat=42.5480, center_lon=75.8750, elevation_m=1550),
        Region(name="Төө-Ашуу ашуусу", oblast="Чүй / Талас", center_lat=42.3417, center_lon=73.8167, elevation_m=3200),
        Region(name="Арсланбоб", oblast="Жалал-Абад", center_lat=41.3358, center_lon=72.9275, elevation_m=1700),
    ]
    db.add_all(regions)
    db.commit()
    for r in regions:
        db.refresh(r)

    zones = [
        HazardZone(
            region_id=regions[0].id,
            name="Ала-Арча — Ак-Сай мөңгүсү жолу",
            hazard_type=HazardType.mudflow,
            lat=42.5410,
            lon=74.5020,
            radius_m=800,
            slope_deg=31.0,
            elevation_m=2650,
            base_risk=RiskLevel.high,
            description="Жайкы ысыкта мөңгүлөр эригенде жана катуу жамгырда сел жүрүү коркунучу бар.",
        ),
        HazardZone(
            region_id=regions[1].id,
            name="Боом — темир жол тилкеси (129-км)",
            hazard_type=HazardType.landslide,
            lat=42.5495,
            lon=75.8790,
            radius_m=600,
            slope_deg=38.5,
            elevation_m=1560,
            base_risk=RiskLevel.high,
            description="Нөшөрлөгөн жамгырдан кийин таш кулоо жана жер көчкү коркунучу жогору.",
        ),
        HazardZone(
            region_id=regions[2].id,
            name="Төө-Ашуу — Түндүк портал",
            hazard_type=HazardType.avalanche,
            lat=42.3480,
            lon=73.8110,
            radius_m=1200,
            slope_deg=41.0,
            elevation_m=3180,
            base_risk=RiskLevel.critical,
            description="Кышкысын жана эрте жазда кар көчкү түшүүчү кооптуу тилке.",
        ),
        HazardZone(
            region_id=regions[3].id,
            name="Арсланбоб — Жарадар айылы эңкейиши",
            hazard_type=HazardType.landslide,
            lat=41.3412,
            lon=72.9310,
            radius_m=700,
            slope_deg=29.0,
            elevation_m=1750,
            base_risk=RiskLevel.medium,
            description="Жазгы жаан-чачын маалында топурактын нымдуулугу жогорулайт.",
        ),
    ]
    db.add_all(zones)
    db.commit()
    for z in zones:
        db.refresh(z)

    weather = [
        WeatherSnapshot(zone_id=zones[0].id, temperature_c=16.5, precipitation_mm=34.0, snow_depth_cm=5.0, wind_speed_ms=6.2),
        WeatherSnapshot(zone_id=zones[1].id, temperature_c=14.0, precipitation_mm=28.0, snow_depth_cm=0.0, wind_speed_ms=9.5),
        WeatherSnapshot(zone_id=zones[2].id, temperature_c=-4.5, precipitation_mm=18.0, snow_depth_cm=115.0, wind_speed_ms=14.0),
        WeatherSnapshot(zone_id=zones[3].id, temperature_c=11.0, precipitation_mm=15.0, snow_depth_cm=0.0, wind_speed_ms=4.0),
    ]
    incidents = [
        IncidentHistory(zone_id=zones[0].id, hazard_type=HazardType.mudflow, severity=RiskLevel.high, summary="2024-жылдын июль айында катуу жамгырдан кийин сел жолду жаап калган."),
        IncidentHistory(zone_id=zones[2].id, hazard_type=HazardType.avalanche, severity=RiskLevel.critical, summary="2025-жылдын февралында кар көчкү түшүп, унаа кыймылы 6 саатка токтотулган."),
    ]
    alerts = [
        Alert(
            zone_id=zones[2].id,
            risk_level=RiskLevel.critical,
            risk_score=0.89,
            title="Төө-Ашууда кар көчкү коркунучу жогору",
            message="Калың кар (115 см) жана катуу шамал (14 м/с) кар көчкү коркунучун күчөтүүдө.",
            recommendation="Түнкү убакта ашуудан өтүүдөн баш тартыңыз, ӨКМдин маалыматын текшериңиз.",
            is_active=True,
        ),
    ]
    db.add_all(weather + incidents + alerts)
    db.commit()
