"""
backend/explain.py
------------------
POST /api/explain
"""

from fastapi import APIRouter, HTTPException
from backend.schemas import ExplainRequest, ExplainResponse
import backend.predictor as predictor_module
import backend.explainer as explainer_module

router = APIRouter()


@router.post("/explain", response_model=ExplainResponse, summary="Generate SHAP + LIME explanations")
def explain(request: ExplainRequest):
    if explainer_module.explainer is None:
        raise HTTPException(status_code=503, detail="Explainer not loaded.")
    raw = request.features.model_dump()
    try:
        prediction  = predictor_module.predictor.predict(raw)
        explanation = explainer_module.explainer.explain(raw, prediction)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Explanation failed: {str(e)}")
    return ExplainResponse(**explanation)
