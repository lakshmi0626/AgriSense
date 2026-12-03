from fastapi import APIRouter, Depends, HTTPException, Query, status
import httpx
from sqlalchemy.orm import Session

from app.core.security import get_current_user
from app.db.models import FarmerProfile, User, WeatherRecord
from app.db.session import get_db

router = APIRouter(prefix="/weather", tags=["Weather"])

WMO_CONDITIONS = {
    0: "Clear sky",
    1: "Mainly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Foggy",
    48: "Rime fog",
    51: "Light drizzle",
    53: "Moderate drizzle",
    55: "Dense drizzle",
    61: "Slight rain",
    63: "Moderate rain",
    65: "Heavy rain",
    80: "Rain showers",
    81: "Moderate rain showers",
    82: "Violent rain showers",
    95: "Thunderstorm",
}


async def fetch_open_meteo(lat: float, lon: float) -> dict:
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": lat,
        "longitude": lon,
        "current": "temperature_2m,relative_humidity_2m,rain,weather_code,wind_speed_10m",
        "daily": "weather_code,temperature_2m_max,temperature_2m_min,precipitation_sum,precipitation_probability_max",
        "timezone": "auto",
        "forecast_days": 5,
    }
    async with httpx.AsyncClient(timeout=12.0) as client:
        resp = await client.get(url, params=params)
        resp.raise_for_status()
        return resp.json()


async def geocode_location(location: str) -> tuple[float, float, str]:
    url = "https://geocoding-api.open-meteo.com/v1/search"
    async with httpx.AsyncClient(timeout=10.0) as client:
        resp = await client.get(url, params={"name": location, "count": 1, "language": "en"})
        resp.raise_for_status()
        data = resp.json()
    results = data.get("results") or []
    if not results:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Could not find weather coordinates for '{location}'",
        )
    top = results[0]
    label = ", ".join(p for p in [top.get("name"), top.get("admin1"), top.get("country")] if p)
    return float(top["latitude"]), float(top["longitude"]), label


@router.get("")
async def get_weather(
    location: str | None = Query(default=None, max_length=120),
    lat: float | None = Query(default=None, ge=-90, le=90),
    lon: float | None = Query(default=None, ge=-180, le=180),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Fetch live location-based weather and 5-day rainfall forecast via Open-Meteo and record it."""
    resolved_label = location
    if lat is None or lon is None:
        profile = db.get(FarmerProfile, current_user.id)
        if not resolved_label and profile and profile.latitude is not None and profile.longitude is not None:
            lat, lon = profile.latitude, profile.longitude
            resolved_label = profile.district or profile.state
        else:
            target = resolved_label or (profile.district if profile and profile.district else "Guntur, Andhra Pradesh")
            try:
                lat, lon, resolved_label = await geocode_location(target)
            except HTTPException:
                raise
            except Exception as exc:
                raise HTTPException(
                    status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                    detail="Weather geocoding service is currently unreachable",
                ) from exc
    else:
        resolved_label = resolved_label or f"{lat:.2f}, {lon:.2f}"

    try:
        raw = await fetch_open_meteo(lat, lon)
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Live weather service is currently unreachable",
        ) from exc

    current = raw.get("current", {})
    daily = raw.get("daily", {})

    code = int(current.get("weather_code", 0))
    condition_text = WMO_CONDITIONS.get(code, "Variable conditions")

    dates = daily.get("time", [])
    forecast = []
    for idx, day in enumerate(dates):
        d_code = int((daily.get("weather_code") or [0])[idx])
        forecast.append(
            {
                "date": day,
                "temp_max_c": float((daily.get("temperature_2m_max") or [0])[idx]),
                "temp_min_c": float((daily.get("temperature_2m_min") or [0])[idx]),
                "rainfall_mm": float((daily.get("precipitation_sum") or [0])[idx]),
                "rain_probability_pct": int((daily.get("precipitation_probability_max") or [0])[idx] or 0),
                "condition_code": d_code,
                "condition_text": WMO_CONDITIONS.get(d_code, "Variable"),
            }
        )

    record = WeatherRecord(
        user_id=current_user.id,
        location_name=resolved_label or "Unknown",
        latitude=lat,
        longitude=lon,
        temperature_c=float(current.get("temperature_2m", 0.0)),
        humidity_pct=float(current.get("relative_humidity_2m", 0.0)),
        rainfall_mm=float(current.get("rain", 0.0)),
        wind_speed_kmh=float(current.get("wind_speed_10m", 0.0)),
        condition_code=code,
        condition_text=condition_text,
        forecast_json=forecast,
        source="open-meteo",
    )
    db.add(record)
    db.commit()
    db.refresh(record)

    return {
        "id": str(record.id),
        "location_name": record.location_name,
        "latitude": record.latitude,
        "longitude": record.longitude,
        "temperature_c": record.temperature_c,
        "humidity_pct": record.humidity_pct,
        "rainfall_mm": record.rainfall_mm,
        "wind_speed_kmh": record.wind_speed_kmh,
        "condition_code": record.condition_code,
        "condition_text": record.condition_text,
        "forecast": forecast,
        "source": record.source,
        "recorded_at": record.recorded_at.isoformat(),
    }
