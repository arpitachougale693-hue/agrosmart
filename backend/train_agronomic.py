"""Train and evaluate Random Forest & XGBoost agronomic suitability pipelines."""

from __future__ import annotations

import json
from pathlib import Path

import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import LabelEncoder, StandardScaler
from xgboost import XGBClassifier

from backend.preprocessing import ENGINEERED_AGRO_FEATURES, clean_agronomic_dataframe

RANDOM_SEED = 42


def _evaluate_classifier(model: Pipeline, x_test: pd.DataFrame, y_test: pd.Series) -> dict:
    preds = model.predict(x_test)
    return {
        "accuracy": round(float(accuracy_score(y_test, preds)), 4),
        "precision_weighted": round(float(precision_score(y_test, preds, average="weighted", zero_division=0)), 4),
        "recall_weighted": round(float(recall_score(y_test, preds, average="weighted", zero_division=0)), 4),
        "f1_weighted": round(float(f1_score(y_test, preds, average="weighted", zero_division=0)), 4),
        "confusion_matrix": confusion_matrix(y_test, preds).tolist(),
    }


def train_agronomic_models(
    data_path: Path | None = None,
    models_dir: Path | None = None,
) -> dict:
    """Fit RF and XGBoost pipelines on a stratified split and persist artifacts."""
    root = Path(__file__).resolve().parents[1]
    data_path = data_path or (root / "data" / "raw" / "crop_recommendation.csv")
    models_dir = models_dir or (root / "models")
    models_dir.mkdir(parents=True, exist_ok=True)

    raw_df = pd.read_csv(data_path)
    clean_df = clean_agronomic_dataframe(raw_df)

    le = LabelEncoder()
    y = le.fit_transform(clean_df["label"])
    x = clean_df[ENGINEERED_AGRO_FEATURES]

    # Leakage-free stratified split BEFORE fitting any scalers or classifiers
    x_train, x_test, y_train, y_test = train_test_split(
        x, y, test_size=0.2, stratify=y, random_state=RANDOM_SEED
    )

    rf_pipeline = Pipeline(
        steps=[
            ("scaler", StandardScaler()),
            (
                "classifier",
                RandomForestClassifier(
                    n_estimators=200,
                    max_depth=16,
                    random_state=RANDOM_SEED,
                    n_jobs=1,
                ),
            ),
        ]
    )
    rf_pipeline.fit(x_train, y_train)
    rf_metrics = _evaluate_classifier(rf_pipeline, x_test, y_test)

    xgb_pipeline = Pipeline(
        steps=[
            ("scaler", StandardScaler()),
            (
                "classifier",
                XGBClassifier(
                    n_estimators=200,
                    learning_rate=0.08,
                    max_depth=5,
                    subsample=0.9,
                    colsample_bytree=0.9,
                    random_state=RANDOM_SEED,
                    eval_metric="mlogloss",
                ),
            ),
        ]
    )
    xgb_pipeline.fit(x_train, y_train)
    xgb_metrics = _evaluate_classifier(xgb_pipeline, x_test, y_test)

    joblib.dump(rf_pipeline, models_dir / "agronomic_rf.joblib")
    joblib.dump(xgb_pipeline, models_dir / "agronomic_xgb.joblib")
    joblib.dump(le, models_dir / "label_encoder.joblib")

    metrics_payload = {
        "features": ENGINEERED_AGRO_FEATURES,
        "classes": le.classes_.tolist(),
        "train_samples": int(len(x_train)),
        "test_samples": int(len(x_test)),
        "random_forest": rf_metrics,
        "xgboost": xgb_metrics,
    }
    (models_dir / "agronomic_metrics.json").write_text(
        json.dumps(metrics_payload, indent=2), encoding="utf-8"
    )
    return metrics_payload


if __name__ == "__main__":
    metrics = train_agronomic_models()
    print(f"RF Accuracy: {metrics['random_forest']['accuracy']:.4f}, F1: {metrics['random_forest']['f1_weighted']:.4f}")
    print(f"XGB Accuracy: {metrics['xgboost']['accuracy']:.4f}, F1: {metrics['xgboost']['f1_weighted']:.4f}")
