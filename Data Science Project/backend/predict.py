"""
backend/predict.py
------------------
POST /api/predict
"""

from fastapi import APIRouter, HTTPException
from backend.schemas import PredictRequest, PredictResponse
import backend.predictor as predictor_module

router = APIRouter()


@router.post("/predict", response_model=PredictResponse, summary="Run credit risk model")
def predict(request: PredictRequest):
    if predictor_module.predictor is None:
        raise HTTPException(status_code=503, detail="Model not loaded. Server starting up.")
    try:
        result = predictor_module.predictor.predict(request.features.model_dump())
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prediction failed: {str(e)}")
    return PredictResponse(**result)
