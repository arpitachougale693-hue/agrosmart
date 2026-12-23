"""SHAP feature attribution and plain-language explanation module."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd
import shap
from sklearn.pipeline import Pipeline

from backend.i18n import format_plain_explanation, translate_feature
from backend.preprocessing import ENGINEERED_AGRO_FEATURES


def _extract_class_shap(raw_shap: Any, class_idx: int, n_features: int) -> np.ndarray:
    """Normalize SHAP output across RF/XGBoost and SHAP versions to a 1D array."""
    if isinstance(raw_shap, list):
        arr = np.asarray(raw_shap[class_idx])
        return arr.reshape(-1)[:n_features]

    arr = np.asarray(raw_shap)
    if arr.ndim == 3:
        # Shape: (n_samples, n_features, n_classes)
        return arr[0, :, class_idx]
    if arr.ndim == 2:
        if arr.shape[1] == n_features:
            return arr[0, :]
        return arr[:, class_idx]
    return arr.reshape(-1)[:n_features]


class CropExplainer:
    """Computes SHAP attributions from tree-based agronomic pipelines."""

    def __init__(self, pipeline: Pipeline) -> None:
        self.pipeline = pipeline
        self.scaler = pipeline.named_steps["scaler"]
        self.classifier = pipeline.named_steps["classifier"]
        self.explainer = shap.TreeExplainer(self.classifier)

    def explain_instance(
        self,
        features_df: pd.DataFrame,
        class_idx: int,
        crop_id: str,
        market: str,
        agro_prob: float,
        market_info: dict[str, Any],
        lang: str = "en",
    ) -> dict[str, Any]:
        """Compute SHAP contributions and localized plain-language explanation."""
        x_scaled = self.scaler.transform(features_df[ENGINEERED_AGRO_FEATURES])
        raw_shap = self.explainer.shap_values(x_scaled)
        shap_vec = _extract_class_shap(raw_shap, class_idx, len(ENGINEERED_AGRO_FEATURES))

        raw_values = features_df.iloc[0]
        attributions: list[dict[str, Any]] = []
        for idx, feat in enumerate(ENGINEERED_AGRO_FEATURES):
            attributions.append(
                {
                    "feature": feat,
                    "feature_label": translate_feature(feat, lang),
                    "value": round(float(raw_values[feat]), 2),
                    "shap_value": round(float(shap_vec[idx]), 4),
                }
            )

        attributions.sort(key=lambda item: abs(item["shap_value"]), reverse=True)

        positive = [
            (item["feature"], item["value"], item["shap_value"])
            for item in attributions
            if item["shap_value"] > 0
        ]
        negative = [
            (item["feature"], item["value"], item["shap_value"])
            for item in attributions
            if item["shap_value"] < 0
        ]

        if not positive:
            positive = [
                (item["feature"], item["value"], item["shap_value"])
                for item in attributions[:3]
            ]

        explanation_text = format_plain_explanation(
            crop_id=crop_id,
            market=market,
            positive_drivers=positive,
            negative_drivers=negative,
            agro_prob=agro_prob,
            market_index=float(market_info["demand_stability_index"]),
            forecast_price=float(market_info["forecast_modal_price"]),
            volatility_key=str(market_info["volatility_key"]),
            lang=lang,
        )

        return {
            "explanation_text": explanation_text,
            "attributions": attributions,
        }
