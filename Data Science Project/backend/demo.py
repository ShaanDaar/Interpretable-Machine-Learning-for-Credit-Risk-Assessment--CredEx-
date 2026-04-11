"""
backend/demo.py
---------------
POST /api/demo
  Full pipeline demo from a dataset row index — no real documents needed.
  Generates fake PDFs, extracts features, runs prediction and explanation.
"""

import os
import sys
import tempfile
import pandas as pd
from fastapi import APIRouter, HTTPException
from backend.schemas import DemoRequest, UploadResponse, FieldConfidence

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from feature_extraction.generators.document_generator import generate_all_docs
from feature_extraction.extractors.feature_extractor  import FullPipelineExtractor
import backend.predictor as predictor_module
import backend.explainer as explainer_module

router    = APIRouter()
extractor = FullPipelineExtractor()

_CSV_PATH = os.path.join(
    os.path.dirname(__file__), "..", "Dataset",
    "lendingclub_100k_project_subset.csv"
)


@router.post("/demo", summary="Full pipeline demo from dataset row")
def demo(request: DemoRequest):
    if predictor_module.predictor is None or explainer_module.explainer is None:
        raise HTTPException(status_code=503, detail="Services not loaded yet.")

    if not os.path.exists(_CSV_PATH):
        raise HTTPException(
            status_code=404,
            detail=f"Dataset not found at {_CSV_PATH}."
        )

    # ── Load row from dataset ──────────────────────────────────────────────────
    try:
        df = pd.read_csv(_CSV_PATH)
        if request.row_index >= len(df):
            raise HTTPException(
                status_code=400,
                detail=f"Row {request.row_index} out of range (dataset has {len(df)} rows)."
            )
        row = df.iloc[request.row_index].to_dict()
        row.pop("loan_status", None)
        row["term"] = str(row.get("term", "36 months")).strip()
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"CSV load failed: {e}")

    with tempfile.TemporaryDirectory() as tmpdir:

        # ── Generate fake PDFs ─────────────────────────────────────────────────
        try:
            paths = generate_all_docs(row, out_dir=tmpdir, seed=request.row_index)
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Document generation failed: {e}")

        # ── Extract features from PDFs ─────────────────────────────────────────
        try:
            extraction = extractor.extract(paths)
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Extraction failed: {e}")

        # ── Predict ────────────────────────────────────────────────────────────
        try:
            prediction = predictor_module.predictor.predict(row)
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Prediction failed: {e}")

        # ── Explain ────────────────────────────────────────────────────────────
        try:
            explanation = explainer_module.explainer.explain(row, prediction)
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Explanation failed: {e}")

    # ── Build upload response ──────────────────────────────────────────────────
    field_details = [
        FieldConfidence(
            feature    = fr.feature,
            value      = fr.value,
            confidence = fr.confidence,
            source_doc = fr.source_doc,
            warning    = fr.warning,
        )
        for fr in extraction.field_results
    ]
    upload_resp = UploadResponse(
        features            = extraction.features,
        confidence_report   = extraction.confidence_report,
        field_details       = field_details,
        missing_features    = extraction.missing_features,
        warnings            = extraction.warnings,
        ready_for_inference = extraction.is_ready_for_inference(),
    )

    # ── Build explanation payload ──────────────────────────────────────────────
    # New explainer structure:
    #   explanation["shap"]["base_value"]          — base probability
    #   explanation["shap"]["prediction"]          — predicted probability
    #   explanation["shap"]["waterfall"]           — waterfall chart data
    #   explanation["shap"]["shap_values"]         — all feature contributions
    #   explanation["lime"]["lime_weights"]        — LIME weights
    #   explanation["lime"]["local_r2"]            — local model fit quality
    #   explanation["summary"]["top_risk_factors"] — top risk factors (text)
    #   explanation["summary"]["top_safe_factors"] — top safe factors (text)
    #   explanation["counterfactual"]              — flip suggestion (str | None)

    return {
        "row_index":  request.row_index,
        "extraction": upload_resp.model_dump(),
        "prediction": prediction,
        "explanation": {
            "base_probability":  explanation["shap"]["base_value"],
            "prediction":        explanation["shap"]["prediction"],
            "top_risk_factors":  explanation["summary"]["top_risk_factors"],
            "top_safe_factors":  explanation["summary"]["top_safe_factors"],
            "shap_waterfall":    explanation["shap"]["waterfall"],
            "shap_values":       explanation["shap"]["shap_values"][:8],
            "lime_weights":      explanation["lime"]["lime_weights"][:5],
            "lime_local_r2":     explanation["lime"]["local_r2"],
            "counterfactual":    explanation["counterfactual"],
        },
    }
