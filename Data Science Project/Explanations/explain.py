"""
routers/explain.py
------------------
POST /api/explain
  Returns full SHAP + LIME explanations for a prediction.

Response shape:
  shap.shap_values  — [{feature, label, shap_value, direction, rank}]
  shap.base_value   — E[f(x)] over training background
  shap.prediction   — f(x*) for this instance
  shap.waterfall    — cumulative path base → prediction (for waterfall chart)

  lime.lime_weights — [{feature, label, weight, condition, direction, rank}]
  lime.local_r2     — fit quality of local linear model
  lime.local_pred   — local model's prediction at instance

  counterfactual    — actionable flip suggestion (str | null)
  summary           — top_risk_factors, top_safe_factors, base_value, prediction
"""

from fastapi import APIRouter, HTTPException
from schemas import ExplainRequest
import services.predictor as predictor_module
import services.explainer as explainer_module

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
        "prediction":    prediction,
        "shap":          explanation["shap"],
        "lime":          explanation["lime"],
        "counterfactual":explanation["counterfactual"],
        "summary":       explanation["summary"],
    }
