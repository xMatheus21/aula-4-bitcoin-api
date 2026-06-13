import os
import sys
from pathlib import Path

from fastapi.testclient import TestClient


API_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(API_ROOT))

os.environ["MODEL_SOURCE"] = "dummy"
os.environ["API_KEY"] = "test-key"

from api.main import app
from api.model_loader import get_model_bundle


client = TestClient(app)


def test_health_works():
    get_model_bundle.cache_clear()
    response = client.get("/health")
    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "ok"
    assert payload["model_loaded"] is True


def test_predict_requires_api_key():
    get_model_bundle.cache_clear()
    response = client.post("/predict", json={"features": {}})
    assert response.status_code == 401


def test_model_info_requires_api_key():
    get_model_bundle.cache_clear()
    response = client.get("/model-info")
    assert response.status_code == 401


def test_model_info_returns_feature_columns():
    get_model_bundle.cache_clear()
    response = client.get("/model-info", headers={"X-API-Key": "test-key"})
    assert response.status_code == 200
    payload = response.json()
    assert payload["model_name"] == "bitcoin_price_forecaster"
    assert payload["model_alias"] == "homol"
    assert payload["model_source"] == "dummy"
    assert "price_usd_current" in payload["feature_columns"]


def test_predict_validates_missing_columns():
    get_model_bundle.cache_clear()
    response = client.post(
        "/predict",
        headers={"X-API-Key": "test-key"},
        json={"features": {"price_usd_current": 100.0}},
    )
    assert response.status_code == 422
    assert "missing_columns" in response.json()["detail"]


def test_predict_returns_prediction():
    get_model_bundle.cache_clear()
    bundle = get_model_bundle()
    features = {column: 1.0 for column in bundle.feature_columns}
    features["price_usd_current"] = 65000.0
    response = client.post(
        "/predict",
        headers={"X-API-Key": "test-key"},
        json={"features": features},
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["predicted_price_usd_d1"] == 65000.0
    assert payload["model_alias"] == "homol"
