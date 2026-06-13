import json
import os
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import mlflow
import mlflow.pyfunc
import numpy as np


DEFAULT_FEATURE_COLUMNS = [
    "price_usd_current",
    "price_usd_lag_1",
    "price_usd_lag_2",
    "price_usd_lag_3",
    "price_usd_lag_7",
    "price_usd_lag_14",
    "price_usd_lag_30",
    "return_1d",
    "log_return_1d",
    "day_of_week",
    "month",
    "quarter",
    "year",
    "rolling_mean_7",
    "rolling_std_7",
    "rolling_min_7",
    "rolling_max_7",
    "rolling_return_7",
    "rolling_mean_14",
    "rolling_std_14",
    "rolling_min_14",
    "rolling_max_14",
    "rolling_return_14",
    "rolling_mean_30",
    "rolling_std_30",
    "rolling_min_30",
    "rolling_max_30",
    "rolling_return_30",
    "AdrActCnt",
    "AdrBalCnt",
    "BlkCnt",
    "CapMrktCurUSD",
    "HashRate",
    "ROI30d",
    "ROI1yr",
    "SplyCur",
    "TxCnt",
    "TxTfrCnt",
    "volume_reported_spot_usd_1d",
]


@dataclass
class ModelBundle:
    model: object
    feature_columns: list[str]
    model_name: str
    model_alias: str
    model_uri: str
    model_source: str


class DummyModel:
    """Small deterministic model used only for local tests."""

    def predict(self, frame):
        current_price = frame.get("price_usd_current")
        if current_price is None:
            return np.repeat(0.0, len(frame))
        return current_price.astype(float).to_numpy()


def _split_feature_columns(value):
    return [item.strip() for item in value.split(",") if item.strip()]


def _load_feature_columns_from_file():
    configured_path = os.getenv("FEATURE_COLUMNS_PATH")
    candidate_paths = []
    if configured_path:
        candidate_paths.append(Path(configured_path))
    candidate_paths.append(Path(__file__).resolve().parents[2] / "runtime" / "artifacts" / "feature_columns.json")

    for path in candidate_paths:
        if path.exists():
            with open(path, "r", encoding="utf-8") as file:
                payload = json.load(file)
            if isinstance(payload, list):
                return payload
            if isinstance(payload, dict) and "feature_columns" in payload:
                return payload["feature_columns"]
    return None


def _load_feature_columns_from_metadata(model):
    metadata = getattr(getattr(model, "metadata", None), "metadata", None)
    if not metadata:
        return None
    columns = metadata.get("feature_columns")
    if isinstance(columns, str):
        try:
            return json.loads(columns)
        except json.JSONDecodeError:
            return _split_feature_columns(columns)
    if isinstance(columns, list):
        return columns
    return None


def _load_dummy_bundle(model_name, model_alias):
    feature_columns = _load_feature_columns_from_file()
    if not feature_columns:
        feature_columns = _split_feature_columns(os.getenv("FEATURE_COLUMNS", ""))
    if not feature_columns:
        feature_columns = DEFAULT_FEATURE_COLUMNS
    return ModelBundle(
        model=DummyModel(),
        feature_columns=feature_columns,
        model_name=model_name,
        model_alias=model_alias,
        model_uri="dummy://local-test-model",
        model_source="dummy",
    )


@lru_cache(maxsize=1)
def get_model_bundle():
    """Load the configured model.

    Returns:
        A ModelBundle with the model, feature columns, and metadata.

    Raises:
        RuntimeError: Raised when MLflow loading fails and dummy mode is disabled.
    """
    model_name = os.getenv("MODEL_NAME", "bitcoin_price_forecaster")
    model_alias = os.getenv("MODEL_ALIAS", "homol")
    model_source = os.getenv("MODEL_SOURCE", "mlflow").lower()

    if model_source == "dummy":
        return _load_dummy_bundle(model_name, model_alias)

    tracking_uri = os.getenv("MLFLOW_TRACKING_URI")
    if tracking_uri:
        mlflow.set_tracking_uri(tracking_uri)

    model_uri = f"models:/{model_name}@{model_alias}"
    try:
        model = mlflow.pyfunc.load_model(model_uri)
        feature_columns = _load_feature_columns_from_metadata(model)
        if not feature_columns:
            feature_columns = _load_feature_columns_from_file()
        if not feature_columns:
            raise RuntimeError("Feature columns were not found in metadata or artifact file.")
        return ModelBundle(
            model=model,
            feature_columns=feature_columns,
            model_name=model_name,
            model_alias=model_alias,
            model_uri=model_uri,
            model_source="mlflow",
        )
    except Exception as exc:
        if os.getenv("ALLOW_DUMMY_MODEL", "").lower() in {"1", "true", "yes"}:
            return _load_dummy_bundle(model_name, model_alias)
        raise RuntimeError(f"Could not load MLflow model from {model_uri}: {exc}") from exc
