import pandas as pd
from fastapi import Depends, FastAPI, HTTPException, status

from .model_loader import get_model_bundle
from .schemas import HealthResponse, ModelInfoResponse, PredictionRequest, PredictionResponse
from .security import require_api_key


app = FastAPI(title="Bitcoin Price Forecasting API", version="1.0.0")


def _try_load_bundle():
    try:
        return get_model_bundle(), None
    except Exception as exc:
        return None, str(exc)


@app.get("/health", response_model=HealthResponse)
def health():
    bundle, error = _try_load_bundle()
    return HealthResponse(
        status="ok" if bundle else "degraded",
        model_loaded=bundle is not None,
        model_source=bundle.model_source if bundle else "unavailable",
    )


@app.get("/model-info", response_model=ModelInfoResponse)
def model_info(api_key=Depends(require_api_key)):
    bundle, error = _try_load_bundle()
    if not bundle:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=error)
    return ModelInfoResponse(
        model_name=bundle.model_name,
        model_alias=bundle.model_alias,
        model_uri=bundle.model_uri,
        model_source=bundle.model_source,
        feature_columns=bundle.feature_columns,
    )


@app.post("/predict", response_model=PredictionResponse)
def predict(request: PredictionRequest, api_key=Depends(require_api_key)):
    bundle, error = _try_load_bundle()
    if not bundle:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=error)

    missing_columns = [column for column in bundle.feature_columns if column not in request.features]
    if missing_columns:
        raise HTTPException(
            status_code=422,
            detail={"missing_columns": missing_columns},
        )

    frame = pd.DataFrame([request.features], columns=bundle.feature_columns)
    for column in ["day_of_week", "month", "quarter", "year"]:
        if column in frame.columns:
            frame[column] = frame[column].astype("int32")

    prediction = bundle.model.predict(frame)
    return PredictionResponse(
        predicted_price_usd_d1=float(prediction[0]),
        model_name=bundle.model_name,
        model_alias=bundle.model_alias,
        model_uri=bundle.model_uri,
    )
