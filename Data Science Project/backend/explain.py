"""
backend/explain.py
------------------
POST /api/explain
  Returns full SHAP + LIME explanations for a prediction.
"""

from fastapi import APIRouter, HTTPException
from backend.schemas import ExplainRequest
import backend.predictor as predictor_module
import backend.explainer as explainer_module

router = APIRouter()


@router.post("/explain", summary="SHAP + LIME explanations for a prediction")
def explain(request: ExplainRequest):
    if explainer_module.explainer is None:
        raise HTTPException(status_code=503, detail="Explainer not loaded.")

    raw = request.features.model_dump()
    try:
        prediction  = predictor_module.predictor.predict(raw)
        explanation = explainer_module.explainer.explain(raw, prediction)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Explanation failed: {str(e)}")

    return {
        "prediction":     prediction,
        "shap":           explanation["shap"],
        "lime":           explanation["lime"],
        "counterfactual": explanation["counterfactual"],
        "summary":        explanation["summary"],
    }
