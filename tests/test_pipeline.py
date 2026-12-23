"""Automated tests for AGROSMART 40-crop, 9-city, multilingual, and AI-voice pipelines."""

from __future__ import annotations

import pandas as pd
import pytest

from backend.api import RecommendRequest, city_climate, health, market_trends, metadata, recommend
from backend.i18n import CROP_NAMES, LANGUAGES, MARKET_NAMES, build_voice_summary, translate_crop
from backend.preprocessing import (
    clean_agronomic_dataframe,
    prepare_market_dataframe,
    validate_soil_weather_input,
)
from backend.recommender import AgroSmartRecommender


def test_validate_soil_weather_rejects_invalid_inputs() -> None:
    with pytest.raises(ValueError):
        validate_soil_weather_input(
            {"N": 50, "P": 40, "K": 40, "temperature": 25, "humidity": 70, "ph": 15.2, "rainfall": 100}
        )
    with pytest.raises(ValueError):
        validate_soil_weather_input(
            {"N": 50, "P": 40, "K": 40, "temperature": 25, "humidity": 70, "ph": 6.5, "rainfall": -10}
        )


def test_clean_agronomic_dataframe_filters_anomalies() -> None:
    df = pd.DataFrame([
        {"N": 80, "P": 40, "K": 40, "temperature": 24, "humidity": 82, "ph": 6.5, "rainfall": 200, "label": "rice"},
        {"N": 80, "P": 40, "K": 40, "temperature": 24, "humidity": 82, "ph": 16.0, "rainfall": 200, "label": "rice"},
        {"N": 80, "P": 40, "K": 40, "temperature": 24, "humidity": 82, "ph": 6.5, "rainfall": -5, "label": "rice"},
    ])
    cleaned = clean_agronomic_dataframe(df)
    assert len(cleaned) == 1
    assert "N_P_ratio" in cleaned.columns
    assert "NPK_sum" in cleaned.columns


def test_prepare_market_dataframe_builds_lag_features() -> None:
    raw = pd.read_csv("data/raw/agmarknet_market_data.csv")
    feat = prepare_market_dataframe(raw)
    assert len(feat) > 0
    assert raw["commodity"].nunique() == 40
    assert raw["market"].nunique() == 9
    for col in ("price_lag_1", "price_lag_3", "rolling_mean_3", "arrival_momentum"):
        assert col in feat.columns
        assert feat[col].isna().sum() == 0


def test_multilingual_translations_cover_all_40_crops_and_9_cities() -> None:
    assert set(LANGUAGES.keys()) == {"en", "kn", "hi"}
    assert len(CROP_NAMES) == 40
    assert len(MARKET_NAMES) == 9
    for crop_id in CROP_NAMES:
        for lang in LANGUAGES:
            label = translate_crop(crop_id, lang)
            assert isinstance(label, str) and len(label.strip()) > 0


def test_city_selection_changes_recommended_crops() -> None:
    rec = AgroSmartRecommender()
    # 1. With city climate adaptation (typical flow when user switches city)
    kalaburagi_res = rec.recommend(
        soil_weather=rec.get_city_climate("Kalaburagi"),
        market="Kalaburagi",
        top_n=3,
        lang="en",
    )
    mangaluru_res = rec.recommend(
        soil_weather=rec.get_city_climate("Mangaluru"),
        market="Mangaluru",
        top_n=3,
        lang="en",
    )
    kal_crops = [r["crop_id"] for r in kalaburagi_res["recommendations"]]
    man_crops = [r["crop_id"] for r in mangaluru_res["recommendations"]]
    assert kal_crops != man_crops

    # 2. Even with identical soil/weather inputs, regional market demand alters rankings
    shared_input = {"N": 80, "P": 48, "K": 45, "temperature": 25.0, "humidity": 76.0, "ph": 6.4, "rainfall": 115.0}
    hub_res = rec.recommend(soil_weather=shared_input, market="Hubballi", top_n=3, agro_weight=0.50, lang="en")
    mys_res = rec.recommend(soil_weather=shared_input, market="Mysuru", top_n=3, agro_weight=0.50, lang="en")
    assert [r["crop_id"] for r in hub_res["recommendations"]] != [r["crop_id"] for r in mys_res["recommendations"]]


def test_voice_summary_generation_multilingual() -> None:
    rec = AgroSmartRecommender()
    for lang in ("en", "kn", "hi"):
        res = rec.recommend(
            soil_weather=rec.get_city_climate("Davangere"),
            market="Davangere",
            top_n=3,
            lang=lang,
        )
        script = build_voice_summary("Davangere", res["recommendations"], lang=lang)
        assert isinstance(script, str) and len(script) > 30


def test_fastapi_endpoints() -> None:
    health_res = health()
    assert health_res["status"] == "ok"

    meta_res = metadata()
    assert len(meta_res["markets"]) == 9
    assert len(meta_res["agronomic_metrics"]["classes"]) == 40
    assert "kn" in meta_res["languages"]

    climate_res = city_climate("Mangaluru")
    assert "rainfall" in climate_res

    req = RecommendRequest(
        N=80,
        P=45,
        K=40,
        temperature=24.5,
        humidity=82.0,
        ph=6.5,
        rainfall=210.0,
        market="Shivamogga",
        model_choice="ensemble",
        top_n=3,
        agro_weight=0.55,
        lang="kn",
    )
    rec_res = recommend(req)
    assert rec_res["language"] == "kn"
    assert len(rec_res["recommendations"]) == 3

    trend_res = market_trends("Kalaburagi", "pigeonpeas")
    assert len(trend_res["history"]) > 0
    assert trend_res["forecast_modal_price"] > 0
