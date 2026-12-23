"""Automated tests for AGROSMART live geolocation and nearest-mandi matching."""

from __future__ import annotations

import pytest

from backend.i18n import MARKET_NAMES, build_location_voice_message
from backend.location import CITY_COORDINATES, find_nearest_city, haversine_km, validate_coordinates


def test_city_coordinates_cover_all_9_markets() -> None:
    assert set(CITY_COORDINATES.keys()) == set(MARKET_NAMES.keys())
    assert len(CITY_COORDINATES) == 9


def test_haversine_distance_sanity() -> None:
    assert haversine_km(14.4644, 75.9218, 14.4644, 75.9218) == pytest.approx(0.0, abs=1e-6)
    # Bengaluru to Mysuru is roughly 125-135 km straight-line
    dist = haversine_km(*CITY_COORDINATES["Bengaluru"], *CITY_COORDINATES["Mysuru"])
    assert 120.0 < dist < 140.0


def test_find_nearest_city_matches_expected_mandis() -> None:
    assert find_nearest_city(12.97, 77.59)["city"] == "Bengaluru"
    assert find_nearest_city(12.91, 74.86)["city"] == "Mangaluru"
    assert find_nearest_city(17.33, 76.83)["city"] == "Kalaburagi"
    assert find_nearest_city(14.48, 75.90)["city"] == "Davangere"
    assert find_nearest_city(13.93, 75.57)["city"] == "Shivamogga"

    result = find_nearest_city(12.97, 77.59)
    assert len(result["all_cities"]) == 9
    assert result["distance_km"] < 2.0


def test_validate_coordinates_rejects_out_of_range() -> None:
    with pytest.raises(ValueError):
        validate_coordinates(95.0, 77.0)
    with pytest.raises(ValueError):
        validate_coordinates(12.9, 190.0)


def test_location_voice_message_multilingual() -> None:
    for lang in ("en", "kn", "hi"):
        msg = build_location_voice_message("Davangere", 12.4, lang=lang)
        assert isinstance(msg, str) and len(msg) > 20
        assert "12" in msg
