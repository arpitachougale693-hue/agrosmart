"""Data cleaning, validation, and feature engineering for AGROSMART."""

from __future__ import annotations

import math
from typing import Any

import numpy as np
import pandas as pd

BASE_AGRO_FEATURES = ["N", "P", "K", "temperature", "humidity", "ph", "rainfall"]
ENGINEERED_AGRO_FEATURES = [
    "N",
    "P",
    "K",
    "temperature",
    "humidity",
    "ph",
    "rainfall",
    "N_P_ratio",
    "N_K_ratio",
    "P_K_ratio",
    "NPK_sum",
]

MARKET_FEATURE_COLUMNS = [
    "market_code",
    "commodity_code",
    "month",
    "sin_month",
    "cos_month",
    "arrivals_tonnes",
    "price_lag_1",
    "price_lag_3",
    "rolling_mean_3",
    "rolling_std_3",
    "arrival_momentum",
]


def validate_soil_weather_input(payload: dict[str, Any]) -> dict[str, float]:
    """Validate and coerce user soil and weather inputs."""
    required = BASE_AGRO_FEATURES
    cleaned: dict[str, float] = {}
    for col in required:
        if col not in payload:
            raise ValueError(f"Missing required input field: {col}")
        cleaned[col] = float(payload[col])

    if not (0.0 <= cleaned["ph"] <= 14.0):
        raise ValueError("Soil pH must be between 0 and 14.")
    if cleaned["rainfall"] < 0.0:
        raise ValueError("Rainfall cannot be negative.")
    if not (0.0 <= cleaned["humidity"] <= 100.0):
        raise ValueError("Humidity must be between 0% and 100%.")
    for nutrient in ("N", "P", "K"):
        if cleaned[nutrient] < 0.0:
            raise ValueError(f"{nutrient} cannot be negative.")
    return cleaned


def add_agronomic_features(df: pd.DataFrame) -> pd.DataFrame:
    """Create soil NPK ratio and aggregate features without mutating input frame."""
    out = df.copy()
    eps = 1e-5
    out["N_P_ratio"] = out["N"] / (out["P"] + eps)
    out["N_K_ratio"] = out["N"] / (out["K"] + eps)
    out["P_K_ratio"] = out["P"] / (out["K"] + eps)
    out["NPK_sum"] = out["N"] + out["P"] + out["K"]
    return out


def clean_agronomic_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """Remove duplicates, missing values, and physically invalid soil/weather records."""
    out = df.dropna(subset=BASE_AGRO_FEATURES + ["label"]).drop_duplicates().copy()
    mask = (
        (out["N"] >= 0)
        & (out["P"] >= 0)
        & (out["K"] >= 0)
        & (out["ph"] >= 0.0)
        & (out["ph"] <= 14.0)
        & (out["humidity"] >= 0.0)
        & (out["humidity"] <= 100.0)
        & (out["rainfall"] >= 0.0)
    )
    out = out.loc[mask].reset_index(drop=True)
    return add_agronomic_features(out)


def prepare_market_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """Clean AGMARKNET market data and engineer lag, rolling, and seasonal features."""
    out = df.dropna(
        subset=["arrival_date", "market", "commodity", "arrivals_tonnes", "modal_price"]
    ).copy()
    out["arrival_date"] = pd.to_datetime(out["arrival_date"])
    out = out[(out["modal_price"] > 0) & (out["arrivals_tonnes"] >= 0)]
    out = out.sort_values(["market", "commodity", "arrival_date"]).reset_index(drop=True)

    out["month"] = out["arrival_date"].dt.month
    out["sin_month"] = np.sin(2.0 * math.pi * out["month"] / 12.0)
    out["cos_month"] = np.cos(2.0 * math.pi * out["month"] / 12.0)

    grp = out.groupby(["market", "commodity"], sort=False)
    out["price_lag_1"] = grp["modal_price"].shift(1)
    out["price_lag_3"] = grp["modal_price"].shift(3)
    out["rolling_mean_3"] = grp["modal_price"].transform(lambda s: s.shift(1).rolling(3).mean())
    out["rolling_std_3"] = grp["modal_price"].transform(lambda s: s.shift(1).rolling(3).std()).fillna(0.0)
    arrival_ma3 = grp["arrivals_tonnes"].transform(lambda s: s.shift(1).rolling(3).mean())
    out["arrival_momentum"] = (out["arrivals_tonnes"] - arrival_ma3) / (arrival_ma3 + 1e-5)

    out = out.dropna(subset=["price_lag_1", "price_lag_3", "rolling_mean_3", "arrival_momentum"])
    return out.reset_index(drop=True)
