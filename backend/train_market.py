"""Train market price forecasting model and compute normalized demand-stability scores."""

from __future__ import annotations

import json
import math
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.metrics import mean_absolute_error, root_mean_squared_error
from xgboost import XGBRegressor

from backend.preprocessing import MARKET_FEATURE_COLUMNS, prepare_market_dataframe

RANDOM_SEED = 42


def _build_demand_index(
    raw_df: pd.DataFrame,
    forecaster: XGBRegressor,
    market_map: dict[str, int],
    commodity_map: dict[str, int],
) -> dict[str, dict[str, dict]]:
    """Compute forecasted modal price and normalized demand-and-stability index per market/crop."""
    feat_df = prepare_market_dataframe(raw_df)
    records: list[dict] = []

    for (market, commodity), grp in feat_df.groupby(["market", "commodity"]):
        grp = grp.sort_values("arrival_date")
        latest = grp.iloc[-1]

        next_month = (int(latest["month"]) % 12) + 1
        next_row = pd.DataFrame(
            [
                {
                    "market_code": market_map[market],
                    "commodity_code": commodity_map[commodity],
                    "month": next_month,
                    "sin_month": math.sin(2.0 * math.pi * next_month / 12.0),
                    "cos_month": math.cos(2.0 * math.pi * next_month / 12.0),
                    "arrivals_tonnes": float(latest["arrivals_tonnes"]),
                    "price_lag_1": float(latest["modal_price"]),
                    "price_lag_3": float(grp.iloc[-3]["modal_price"]) if len(grp) >= 3 else float(latest["modal_price"]),
                    "rolling_mean_3": float(grp["modal_price"].tail(3).mean()),
                    "rolling_std_3": float(grp["modal_price"].tail(3).std(ddof=0)),
                    "arrival_momentum": float(latest["arrival_momentum"]),
                }
            ]
        )[MARKET_FEATURE_COLUMNS]

        forecast_price = max(300.0, float(forecaster.predict(next_row)[0]))
        recent_mean_price = float(grp["modal_price"].tail(6).mean())
        recent_std_price = float(grp["modal_price"].tail(6).std(ddof=0))
        cv_volatility = recent_std_price / max(1.0, recent_mean_price)

        price_growth = (forecast_price - float(latest["modal_price"])) / max(1.0, float(latest["modal_price"]))
        arrival_trend = float(grp["arrival_momentum"].tail(3).mean())

        # Raw composite: rewards positive price trend and healthy arrival momentum, penalizes volatility
        raw_score = 0.45 * price_growth + 0.35 * arrival_trend - 1.2 * cv_volatility

        records.append(
            {
                "market": market,
                "commodity": commodity,
                "latest_modal_price": round(float(latest["modal_price"]), 2),
                "forecast_modal_price": round(forecast_price, 2),
                "price_change_pct": round(price_growth * 100.0, 2),
                "latest_arrivals_tonnes": round(float(latest["arrivals_tonnes"]), 2),
                "volatility_cv": round(cv_volatility, 4),
                "raw_score": raw_score,
            }
        )

    summary_df = pd.DataFrame(records)
    output: dict[str, dict[str, dict]] = {}

    # Normalize demand-stability index per market into [0.15, 0.98] for clear multi-criteria blending
    for market, m_grp in summary_df.groupby("market"):
        lo = float(m_grp["raw_score"].min())
        hi = float(m_grp["raw_score"].max())
        span = max(1e-6, hi - lo)
        output[market] = {}
        for _, row in m_grp.iterrows():
            norm_score = 0.15 + 0.83 * ((float(row["raw_score"]) - lo) / span)
            cv = float(row["volatility_cv"])
            vol_key = "volatility_low" if cv < 0.08 else ("volatility_med" if cv < 0.15 else "volatility_high")
            output[market][row["commodity"]] = {
                "latest_modal_price": row["latest_modal_price"],
                "forecast_modal_price": row["forecast_modal_price"],
                "price_change_pct": row["price_change_pct"],
                "latest_arrivals_tonnes": row["latest_arrivals_tonnes"],
                "volatility_cv": row["volatility_cv"],
                "volatility_key": vol_key,
                "demand_stability_index": round(norm_score, 4),
            }

    return output


def train_market_model(
    data_path: Path | None = None,
    models_dir: Path | None = None,
) -> dict:
    """Fit XGBoost price forecaster using a chronological split and compute market demand scores."""
    root = Path(__file__).resolve().parents[1]
    data_path = data_path or (root / "data" / "raw" / "agmarknet_market_data.csv")
    models_dir = models_dir or (root / "models")
    models_dir.mkdir(parents=True, exist_ok=True)

    raw_df = pd.read_csv(data_path)
    feat_df = prepare_market_dataframe(raw_df)

    markets = sorted(feat_df["market"].unique().tolist())
    commodities = sorted(feat_df["commodity"].unique().tolist())
    market_map = {m: i for i, m in enumerate(markets)}
    commodity_map = {c: i for i, c in enumerate(commodities)}

    feat_df["market_code"] = feat_df["market"].map(market_map)
    feat_df["commodity_code"] = feat_df["commodity"].map(commodity_map)

    # Strict chronological train/test split to prevent future data leakage
    unique_dates = sorted(feat_df["arrival_date"].unique())
    split_idx = max(1, int(len(unique_dates) * 0.8))
    cutoff_date = unique_dates[split_idx]

    train_df = feat_df[feat_df["arrival_date"] < cutoff_date]
    test_df = feat_df[feat_df["arrival_date"] >= cutoff_date]

    x_train = train_df[MARKET_FEATURE_COLUMNS]
    y_train = train_df["modal_price"]
    x_test = test_df[MARKET_FEATURE_COLUMNS]
    y_test = test_df["modal_price"]

    model = XGBRegressor(
        n_estimators=250,
        learning_rate=0.06,
        max_depth=5,
        subsample=0.9,
        colsample_bytree=0.9,
        random_state=RANDOM_SEED,
    )
    model.fit(x_train, y_train)

    preds = model.predict(x_test)
    mae = float(mean_absolute_error(y_test, preds))
    rmse = float(root_mean_squared_error(y_test, preds))

    # Refit on full available history for live forecasting
    full_model = XGBRegressor(
        n_estimators=250,
        learning_rate=0.06,
        max_depth=5,
        subsample=0.9,
        colsample_bytree=0.9,
        random_state=RANDOM_SEED,
    )
    full_model.fit(feat_df[MARKET_FEATURE_COLUMNS], feat_df["modal_price"])

    market_summary = _build_demand_index(raw_df, full_model, market_map, commodity_map)

    joblib.dump(full_model, models_dir / "market_xgb.joblib")
    metrics_payload = {
        "cutoff_date": pd.Timestamp(cutoff_date).strftime("%Y-%m-%d"),
        "train_samples": int(len(train_df)),
        "test_samples": int(len(test_df)),
        "mae_inr": round(mae, 2),
        "rmse_inr": round(rmse, 2),
        "markets": markets,
        "commodities": commodities,
    }
    (models_dir / "market_metrics.json").write_text(
        json.dumps(metrics_payload, indent=2), encoding="utf-8"
    )
    (models_dir / "market_summary.json").write_text(
        json.dumps(market_summary, indent=2), encoding="utf-8"
    )
    return metrics_payload


if __name__ == "__main__":
    metrics = train_market_model()
    print(f"Market Forecaster -> MAE: INR {metrics['mae_inr']}, RMSE: INR {metrics['rmse_inr']}")
