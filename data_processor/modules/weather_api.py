# weather_api.py
from __future__ import annotations

from typing import Dict, Tuple
import requests

OPEN_METEO_URL = "https://api.open-meteo.com/v1/forecast"

def fetch_daily_temps(
    latitude: float,
    longitude: float,
    start_date: str,
    end_date: str,
    timezone: str = "Europe/Lisbon",
) -> Dict[str, Tuple[float, float]]:
    """
    Fetch daily min/max temperatures from Open-Meteo for a date range.

    Args:
        latitude, longitude: location
        start_date, end_date: ISO dates 'YYYY-MM-DD'
        timezone: e.g. 'Europe/Lisbon'

    Returns:
        dict mapping date_iso -> (temp_min_c, temp_max_c)
        Example: { "2026-01-19": (7.5, 14.0) }
    """
    if (start_date == ""):
        start_date = "2026-01-19"
    if (end_date == ""):
        end_date = "2026-02-04"

    params = {
        "latitude": latitude,
        "longitude": longitude,
        "daily": "temperature_2m_min,temperature_2m_max",
        "start_date": start_date,
        "end_date": end_date,
        "timezone": timezone,
    }

    response = requests.get(OPEN_METEO_URL, params=params, timeout=15)
    response.raise_for_status()
    data = response.json()

    daily = data.get("daily") or {}
    times = daily.get("time") or []
    tmins = daily.get("temperature_2m_min") or []
    tmaxs = daily.get("temperature_2m_max") or []

    if not (len(times) == len(tmins) == len(tmaxs)):
        raise ValueError(
            f"Unexpected Open-Meteo response lengths: "
            f"time={len(times)}, min={len(tmins)}, max={len(tmaxs)}"
        )

    out: Dict[str, Tuple[float, float]] = {}
    for d, tmin, tmax in zip(times, tmins, tmaxs):
        if tmin is None or tmax is None:
            continue
        # ensure floats (sometimes APIs return ints)
        out[str(d)] = (float(tmin), float(tmax))

    return out
