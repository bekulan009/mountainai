from typing import Optional
import httpx
from mysite.config import OLLAMA_URL, OLLAMA_MODEL
from mysite.database.models import HazardZone, WeatherSnapshot, HazardType, RiskLevel


def compute_risk_score(
    zone: HazardZone,
    weather: Optional[WeatherSnapshot],
    incident_count: int,
) -> tuple[float, RiskLevel]:
    """Compute a normalized risk score [0.0, 1.0] from terrain, weather, and history."""
    score = 0.20

    # Terrain contribution
    if zone.slope_deg >= 35:
        score += 0.25
    elif zone.slope_deg >= 25:
        score += 0.15

    # Historical incidents contribution
    score += min(incident_count * 0.10, 0.25)

    # Weather contribution tailored to hazard type
    if weather:
        if zone.hazard_type in (HazardType.mudflow, HazardType.landslide):
            if weather.precipitation_mm >= 30:
                score += 0.30
            elif weather.precipitation_mm >= 15:
                score += 0.15
            if zone.hazard_type == HazardType.mudflow and weather.temperature_c >= 15:
                score += 0.10  # glacial melt factor
        elif zone.hazard_type == HazardType.avalanche:
            if weather.snow_depth_cm >= 80:
                score += 0.25
            elif weather.snow_depth_cm >= 40:
                score += 0.15
            if weather.wind_speed_ms >= 12:
                score += 0.15

    score = round(min(max(score, 0.0), 1.0), 2)

    if score >= 0.80:
        level = RiskLevel.critical
    elif score >= 0.60:
        level = RiskLevel.high
    elif score >= 0.35:
        level = RiskLevel.medium
    else:
        level = RiskLevel.low

    return score, level


def _fallback_advice(zone: HazardZone, score: float, level: RiskLevel) -> str:
    recommendations = {
        RiskLevel.critical: "Өтө кооптуу! Бул аймакка барбаңыз жана ӨКМ (112) эскертүүлөрүн аткарыңыз.",
        RiskLevel.high: "Коркунуч жогору. Маршрутту өзгөртүү же аба ырайы турукташканча күтүү сунушталат.",
        RiskLevel.medium: "Орточо коркунуч. Аба ырайын көзөмөлдөп, этияттык менен жүрүңүз.",
        RiskLevel.low: "Абал туруктуу. Стандарттык тоо коопсуздук эрежелерин сактаңыз.",
    }
    return (
        f"Аймак: {zone.name} ({zone.hazard_type.value}). "
        f"Эсептелген тобокелдик: {score} ({level.value}). "
        f"Сунуш: {recommendations[level]}"
    )


async def generate_ai_assessment(
    zone: HazardZone,
    weather: Optional[WeatherSnapshot],
    incident_count: int,
    question: Optional[str] = None,
) -> dict:
    """Analyze zone risk and optionally enrich explanation with local Ollama LLM."""
    score, level = compute_risk_score(zone, weather, incident_count)
    fallback_text = _fallback_advice(zone, score, level)

    weather_info = (
        f"temp={weather.temperature_c}C, precip={weather.precipitation_mm}mm, "
        f"snow={weather.snow_depth_cm}cm, wind={weather.wind_speed_ms}m/s"
        if weather
        else "no recent weather snapshot"
    )

    prompt = (
        f"You are SafeMountain AI for Kyrgyzstan mountain safety.\n"
        f"Zone: {zone.name}, type: {zone.hazard_type.value}, slope: {zone.slope_deg} deg, "
        f"elevation: {zone.elevation_m} m, incidents: {incident_count}, weather: {weather_info}.\n"
        f"Computed risk score: {score} ({level.value}).\n"
        f"User question: {question or 'Give a short safety warning and recommendation in Kyrgyz or Russian.'}"
    )

    ai_source = "rule_engine"
    analysis = fallback_text

    try:
        async with httpx.AsyncClient(timeout=4.0) as client:
            resp = await client.post(
                f"{OLLAMA_URL}/api/generate",
                json={"model": OLLAMA_MODEL, "prompt": prompt, "stream": False},
            )
            if resp.status_code == 200:
                text = resp.json().get("response", "").strip()
                if text:
                    analysis = text
                    ai_source = f"ollama:{OLLAMA_MODEL}"
    except Exception:
        pass

    return {
        "zone_id": zone.id,
        "zone_name": zone.name,
        "hazard_type": zone.hazard_type.value,
        "risk_score": score,
        "risk_level": level.value,
        "incident_count": incident_count,
        "source": ai_source,
        "analysis": analysis,
    }
