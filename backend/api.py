"""FastAPI REST backend for AGROSMART."""

from __future__ import annotations

from functools import lru_cache
from typing import Literal

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from backend.i18n import LANGUAGES
from backend.recommender import AgroSmartRecommender

app = FastAPI(
    title="AGROSMART API",
    description="AI-Assisted Crop Recommendation System based on Soil, Weather, and Market Demand",
    version="1.0.0",
)


class RecommendRequest(BaseModel):
    N: float = Field(..., ge=0, description="Soil Nitrogen (kg/ha)")
    P: float = Field(..., ge=0, description="Soil Phosphorus (kg/ha)")
    K: float = Field(..., ge=0, description="Soil Potassium (kg/ha)")
    temperature: float = Field(..., description="Ambient Temperature (C)")
    humidity: float = Field(..., ge=0, le=100, description="Relative Humidity (%)")
    ph: float = Field(..., ge=0, le=14, description="Soil pH")
    rainfall: float = Field(..., ge=0, description="Seasonal Rainfall (mm)")
    market: str = Field(default="Davangere")
    model_choice: Literal["xgboost", "random_forest", "ensemble"] = Field(default="xgboost")
    top_n: int = Field(default=3, ge=1, le=10)
    agro_weight: float = Field(default=0.55, ge=0.0, le=1.0)
    lang: Literal["en", "kn", "hi"] = Field(default="en")


@lru_cache(maxsize=1)
def get_recommender() -> AgroSmartRecommender:
    return AgroSmartRecommender()


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "agrosmart-backend"}


@app.get("/metadata")
def metadata() -> dict:
    rec = get_recommender()
    return {
        "languages": LANGUAGES,
        "markets": rec.get_available_markets(),
        "agronomic_metrics": rec.agronomic_metrics,
        "market_metrics": rec.market_metrics,
    }


@app.get("/city-climate/{market}")
def city_climate(market: str) -> dict[str, float]:
    rec = get_recommender()
    return rec.get_city_climate(market)


@app.post("/recommend")
def recommend(req: RecommendRequest) -> dict:
    rec = get_recommender()
    try:
        return rec.recommend(
            soil_weather={
                "N": req.N,
                "P": req.P,
                "K": req.K,
                "temperature": req.temperature,
                "humidity": req.humidity,
                "ph": req.ph,
                "rainfall": req.rainfall,
            },
            market=req.market,
            model_choice=req.model_choice,
            top_n=req.top_n,
            agro_weight=req.agro_weight,
            lang=req.lang,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.get("/market-trends/{market}/{commodity}")
def market_trends(market: str, commodity: str) -> dict:
    rec = get_recommender()
    trend = rec.get_market_trend(market=market, commodity=commodity)
    if not trend["history"]:
        raise HTTPException(status_code=404, detail="Market or commodity trend not found.")
    return trend
