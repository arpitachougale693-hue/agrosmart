"""Geolocation utilities for matching live farmer GPS coordinates to the nearest mandi city.

All matching is performed locally against the 9 supported Karnataka mandi cities so
raw farmer coordinates are never sent to any external geocoding service.
"""

from __future__ import annotations

import math
from typing import Any

# Latitude, longitude (decimal degrees) for all 9 supported Karnataka mandi cities
CITY_COORDINATES: dict[str, tuple[float, float]] = {
    "Davangere": (14.4644, 75.9218),
    "Bengaluru": (12.9716, 77.5946),
    "Hubballi": (15.3647, 75.1240),
    "Mysuru": (12.2958, 76.6394),
    "Belagavi": (15.8497, 74.4977),
    "Shivamogga": (13.9299, 75.5681),
    "Mangaluru": (12.9141, 74.8560),
    "Kalaburagi": (17.3297, 76.8343),
    "Mandya": (12.5218, 76.8951),
}

_EARTH_RADIUS_KM = 6371.0088


def validate_coordinates(lat: float, lon: float) -> tuple[float, float]:
    """Validate decimal latitude and longitude bounds."""
    lat_f = float(lat)
    lon_f = float(lon)
    if not (math.isfinite(lat_f) and -90.0 <= lat_f <= 90.0):
        raise ValueError(f"Latitude must be between -90 and 90, got {lat}.")
    if not (math.isfinite(lon_f) and -180.0 <= lon_f <= 180.0):
        raise ValueError(f"Longitude must be between -180 and 180, got {lon}.")
    return lat_f, lon_f


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Compute great-circle distance in kilometers between two GPS points."""
    lat1_r, lon1_r = math.radians(lat1), math.radians(lon1)
    lat2_r, lon2_r = math.radians(lat2), math.radians(lon2)
    dlat = lat2_r - lat1_r
    dlon = lon2_r - lon1_r
    a = (
        math.sin(dlat / 2.0) ** 2
        + math.cos(lat1_r) * math.cos(lat2_r) * math.sin(dlon / 2.0) ** 2
    )
    c = 2.0 * math.atan2(math.sqrt(a), math.sqrt(max(0.0, 1.0 - a)))
    return _EARTH_RADIUS_KM * c


def find_nearest_city(lat: float, lon: float) -> dict[str, Any]:
    """Find the nearest supported mandi city to the given GPS coordinates."""
    lat_f, lon_f = validate_coordinates(lat, lon)

    distances: list[dict[str, Any]] = []
    for city, (c_lat, c_lon) in CITY_COORDINATES.items():
        dist = haversine_km(lat_f, lon_f, c_lat, c_lon)
        distances.append(
            {
                "city": city,
                "lat": c_lat,
                "lon": c_lon,
                "distance_km": round(dist, 1),
            }
        )

    distances.sort(key=lambda item: item["distance_km"])
    nearest = distances[0]
    return {
        "city": nearest["city"],
        "distance_km": nearest["distance_km"],
        "city_lat": nearest["lat"],
        "city_lon": nearest["lon"],
        "user_lat": lat_f,
        "user_lon": lon_f,
        "all_cities": distances,
    }
