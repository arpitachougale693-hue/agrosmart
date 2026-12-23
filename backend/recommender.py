"""Multi-criteria crop recommendation engine combining agronomic suitability and city market demand."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import joblib
import pandas as pd

from backend.explainer import CropExplainer
from backend.generate_datasets import CITY_PROFILES
from backend.i18n import get_farming_tip, translate_crop, translate_market
from backend.preprocessing import (
    ENGINEERED_AGRO_FEATURES,
    add_agronomic_features,
    validate_soil_weather_input,
)


class AgroSmartRecommender:
    """Loads trained models and generates ranked, city-reactive, explainable crop recommendations."""

    def __init__(self, models_dir: Path | None = None, data_dir: Path | None = None) -> None:
        root = Path(__file__).resolve().parents[1]
        self.models_dir = models_dir or (root / "models")
        self.data_dir = data_dir or (root / "data" / "raw")

        self.rf_model = joblib.load(self.models_dir / "agronomic_rf.joblib")
        self.xgb_model = joblib.load(self.models_dir / "agronomic_xgb.joblib")
        self.label_encoder = joblib.load(self.models_dir / "label_encoder.joblib")

        self._rf_explainer: CropExplainer | None = None
        self._xgb_explainer: CropExplainer | None = None

        self.market_summary: dict[str, dict[str, dict[str, Any]]] = json.loads(
            (self.models_dir / "market_summary.json").read_text(encoding="utf-8")
        )
        self.agronomic_metrics: dict[str, Any] = json.loads(
            (self.models_dir / "agronomic_metrics.json").read_text(encoding="utf-8")
        )
        self.market_metrics: dict[str, Any] = json.loads(
            (self.models_dir / "market_metrics.json").read_text(encoding="utf-8")
        )

    def get_available_markets(self) -> list[str]:
        return sorted(self.market_summary.keys())

    def get_city_climate(self, market: str) -> dict[str, float]:
        """Return typical soil and weather profile for a selected city."""
        profile = CITY_PROFILES.get(market)
        if not profile:
            return {"N": 80, "P": 48, "K": 40, "temperature": 25.0, "humidity": 75.0, "ph": 6.5, "rainfall": 110.0}
        return dict(profile["climate"])

    def recommend(
        self,
        soil_weather: dict[str, Any],
        market: str = "Davangere",
        model_choice: str = "xgboost",
        top_n: int = 3,
        agro_weight: float = 0.55,
        lang: str = "en",
        viability_threshold: float = 0.015,
    ) -> dict[str, Any]:
        """Rank crops by combined agronomic suitability and city market demand, with SHAP explanations."""
        cleaned = validate_soil_weather_input(soil_weather)
        if market not in self.market_summary:
            raise ValueError(f"Unsupported market '{market}'. Available: {self.get_available_markets()}")
        if not (0.0 <= agro_weight <= 1.0):
            raise ValueError("agro_weight must be between 0.0 and 1.0.")

        top_n = max(1, min(int(top_n), len(self.label_encoder.classes_)))
        market_weight = 1.0 - agro_weight

        input_df = add_agronomic_features(pd.DataFrame([cleaned]))[ENGINEERED_AGRO_FEATURES]

        model_key = model_choice.lower()
        if model_key == "random_forest":
            probs = self.rf_model.predict_proba(input_df)[0]
            if self._rf_explainer is None:
                self._rf_explainer = CropExplainer(self.rf_model)
            explainer = self._rf_explainer
        elif model_key == "ensemble":
            rf_probs = self.rf_model.predict_proba(input_df)[0]
            xgb_probs = self.xgb_model.predict_proba(input_df)[0]
            probs = 0.5 * rf_probs + 0.5 * xgb_probs
            if self._xgb_explainer is None:
                self._xgb_explainer = CropExplainer(self.xgb_model)
            explainer = self._xgb_explainer
        else:
            probs = self.xgb_model.predict_proba(input_df)[0]
            if self._xgb_explainer is None:
                self._xgb_explainer = CropExplainer(self.xgb_model)
            explainer = self._xgb_explainer

        classes = self.label_encoder.classes_
        market_crops = self.market_summary[market]
        priority_crops = set(CITY_PROFILES.get(market, {}).get("priority_crops", []))

        candidates: list[dict[str, Any]] = []
        for idx, crop_id in enumerate(classes):
            agro_prob = float(probs[idx])
            m_info = market_crops.get(
                crop_id,
                {
                    "latest_modal_price": 0.0,
                    "forecast_modal_price": 0.0,
                    "price_change_pct": 0.0,
                    "latest_arrivals_tonnes": 0.0,
                    "volatility_cv": 0.1,
                    "volatility_key": "volatility_med",
                    "demand_stability_index": 0.5,
                },
            )
            market_score = float(m_info["demand_stability_index"])
            is_regional = crop_id in priority_crops
            # Regional specialty alignment bonus reflects local mandi infrastructure & buyer demand
            regional_bonus = 0.08 if is_regional else 0.0
            combined_score = agro_weight * agro_prob + market_weight * market_score + regional_bonus
            candidates.append(
                {
                    "class_idx": idx,
                    "crop_id": crop_id,
                    "agro_prob": agro_prob,
                    "market_score": market_score,
                    "is_regional_specialty": is_regional,
                    "combined_score": min(1.0, combined_score),
                    "market_info": m_info,
                }
            )

        # Gate out agronomically unviable crops unless fewer than top_n pass
        viable = [c for c in candidates if c["agro_prob"] >= viability_threshold]
        if len(viable) >= top_n:
            pool = viable
        else:
            # Keep top agronomic candidates plus viable regional specialties
            pool = sorted(candidates, key=lambda c: c["agro_prob"], reverse=True)[: max(top_n + 4, 8)]

        ranked = sorted(pool, key=lambda c: c["combined_score"], reverse=True)[:top_n]

        recommendations: list[dict[str, Any]] = []
        for rank_idx, item in enumerate(ranked, start=1):
            crop_id = item["crop_id"]
            m_info = item["market_info"]
            shap_result = explainer.explain_instance(
                features_df=input_df,
                class_idx=item["class_idx"],
                crop_id=crop_id,
                market=market,
                agro_prob=item["agro_prob"],
                market_info=m_info,
                lang=lang,
            )
            recommendations.append(
                {
                    "rank": rank_idx,
                    "crop_id": crop_id,
                    "crop_name": translate_crop(crop_id, lang),
                    "combined_score": round(item["combined_score"], 4),
                    "agronomic_probability": round(item["agro_prob"], 4),
                    "market_demand_index": round(item["market_score"], 4),
                    "is_regional_specialty": item["is_regional_specialty"],
                    "latest_modal_price": m_info["latest_modal_price"],
                    "forecast_modal_price": m_info["forecast_modal_price"],
                    "price_change_pct": m_info["price_change_pct"],
                    "latest_arrivals_tonnes": m_info["latest_arrivals_tonnes"],
                    "volatility_key": m_info["volatility_key"],
                    "explanation": shap_result["explanation_text"],
                    "shap_attributions": shap_result["attributions"],
                    "farming_tip": get_farming_tip(crop_id, lang),
                }
            )

        return {
            "language": lang,
            "market": market,
            "market_name": translate_market(market, lang),
            "model_used": model_key,
            "weights": {"agronomic": round(agro_weight, 2), "market": round(market_weight, 2)},
            "recommendations": recommendations,
        }

    def get_market_trend(self, market: str, commodity: str) -> dict[str, Any]:
        """Return historical time-series and next-period forecast for a market/commodity pair."""
        market_df = pd.read_csv(self.data_dir / "agmarknet_market_data.csv")
        sub = market_df[(market_df["market"] == market) & (market_df["commodity"] == commodity)].copy()
        sub["arrival_date"] = pd.to_datetime(sub["arrival_date"])
        sub = sub.sort_values("arrival_date")

        summary = self.market_summary.get(market, {}).get(commodity, {})
        history = [
            {
                "date": row["arrival_date"].strftime("%Y-%m-%d"),
                "modal_price": float(row["modal_price"]),
                "min_price": float(row["min_price"]),
                "max_price": float(row["max_price"]),
                "arrivals_tonnes": float(row["arrivals_tonnes"]),
            }
            for _, row in sub.iterrows()
        ]
        return {
            "market": market,
            "commodity": commodity,
            "history": history,
            "forecast_modal_price": summary.get("forecast_modal_price"),
            "demand_stability_index": summary.get("demand_stability_index"),
            "price_change_pct": summary.get("price_change_pct"),
        }
