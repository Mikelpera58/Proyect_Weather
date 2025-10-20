from __future__ import annotations
import httpx
from typing import Optional, Dict, Any, List

BASE_GEOCODING = "https://geocoding-api.open-meteo.com/v1/search"
BASE_FORECAST = "https://api.open-meteo.com/v1/forecast"

class WeatherService:
     def __init__(self, timeout: float = 15.0):
        self.client = httpx.Client(timeout=timeout)

     def geocode_city(self, name: str) -> Optional[Dict[str, Any]]:
        params = {"name": name, "count": 1, "language": "es", "format": "json"}
        r = self.client.get(BASE_GEOCODING, params=params)
        r.raise_for_status()
        data = r.json()
        results: List[Dict[str, Any]] = data.get("results") or []
        return results[0] if results else None
     
     def current_and_hourly(self, lat: float, lon: float) -> Dict[str, Any]:
        params = {
            "latitude": lat,
            "longitude": lon,
            "current": "temperature_2m,relative_humidity_2m,wind_speed_10m,weather_code",
            "hourly": "temperature_2m,weather_code",
            "forecast_hours": 24,
            "timezone": "auto",
        }
        r = self.client.get(BASE_FORECAST, params=params)
        r.raise_for_status()
        return r.json()
     
     def close(self):
        self.client.close()