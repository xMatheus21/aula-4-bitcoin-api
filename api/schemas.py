from pydantic import BaseModel, Field


class PredictionRequest(BaseModel):
    """Request body for one engineered feature row."""

    features: dict[str, float] = Field(
        ...,
        description="One row with the engineered features expected by the model.",
    )


class PredictionResponse(BaseModel):
    """Prediction response returned by the API."""

    predicted_price_usd_d1: float
    model_name: str
    model_alias: str
    model_uri: str


class HealthResponse(BaseModel):
    """Health response for deployment checks."""

    status: str
    model_loaded: bool
    model_source: str


class ModelInfoResponse(BaseModel):
    """Information about the loaded model."""

    model_name: str
    model_alias: str
    model_uri: str
    model_source: str
    feature_columns: list[str]
