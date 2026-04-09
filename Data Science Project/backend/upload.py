"""
backend/upload.py
-----------------
POST /api/upload
  Accepts 3 PDF files, runs the feature extractor, returns features + confidence scores.
"""

import os
import sys
import shutil
import tempfile

from fastapi import APIRouter, File, UploadFile, HTTPException

# Make the feature_extraction package importable from the project root
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from feature_extraction.extractors.feature_extractor import FullPipelineExtractor
from backend.schemas import UploadResponse, FieldConfidence

router    = APIRouter()
extractor = FullPipelineExtractor()


@router.post("/upload", response_model=UploadResponse, summary="Extract features from uploaded PDFs")
async def upload_documents(
    loan_application: UploadFile = File(..., description="Loan application form PDF"),
    pay_stub:         UploadFile = File(..., description="Pay stub / salary slip PDF"),
    credit_bureau:    UploadFile = File(..., description="Credit bureau report PDF"),
):
    with tempfile.TemporaryDirectory() as tmpdir:
        paths = {}
        for doc_type, file in [
            ("loan_application", loan_application),
            ("pay_stub",         pay_stub),
            ("credit_bureau",    credit_bureau),
        ]:
            if not file.filename.lower().endswith(".pdf"):
                raise HTTPException(
                    status_code=415,
                    detail=f"{doc_type}: only PDF files are accepted."
                )
            dest = os.path.join(tmpdir, f"{doc_type}.pdf")
            with open(dest, "wb") as f:
                shutil.copyfileobj(file.file, f)
            paths[doc_type] = dest

        result = extractor.extract(paths)

        field_details = [
            FieldConfidence(
                feature    = fr.feature,
                value      = fr.value,
                confidence = fr.confidence,
                source_doc = fr.source_doc,
                warning    = fr.warning,
            )
            for fr in result.field_results
        ]

        return UploadResponse(
            features            = result.features,
            confidence_report   = result.confidence_report,
            field_details       = field_details,
            missing_features    = result.missing_features,
            warnings            = result.warnings,
            ready_for_inference = result.is_ready_for_inference(),
        )
