"""
schemas.py
----------
All Pydantic request and response models for the FastAPI backend.
"""

from pydantic import BaseModel, Field
from typing import Optional


# ── Core feature model ─────────────────────────────────────────────────────────

class RawFeatures(BaseModel):
    """The 12 features extracted from documents — matches LendingClub columns."""
    loan_amnt:      float = Field(..., gt=0,  description="Requested loan amount in USD")
    term:           str   = Field(...,        description="'36 months' or '60 months'")
    emp_length:     str   = Field(...,        description="e.g. '6 years', '10+ years'")
    home_ownership: str   = Field(...,        description="MORTGAGE | RENT | OWN | OTHER")
    annual_inc:     float = Field(..., gt=0,  description="Annual gross income in USD")
    purpose:        str   = Field(...,        description="e.g. 'debt_consolidation'")
    addr_state:     str   = Field(...,        description="Two-letter US state code")
    dti:            float = Field(..., ge=0,  description="Debt-to-income ratio %")
    delinq_2yrs:    float = Field(..., ge=0,  description="Delinquencies in past 2 years")
    inq_last_6mths: float = Field(..., ge=0,  description="Credit inquiries last 6 months")
    revol_util:     float = Field(..., ge=0,  description="Revolving utilization %")
    total_acc:      float = Field(..., gt=0,  description="Total credit accounts")


# ── /upload ────────────────────────────────────────────────────────────────────

class FieldConfidence(BaseModel):
    feature:    str
    value:      Optional[object]
    confidence: float
    source_doc: str
    warning:    Optional[str] = None


class UploadResponse(BaseModel):
    features:            dict
    confidence_report:   dict[str, float]
    field_details:       list[FieldConfidence]
    missing_features:    list[str]
    warnings:            list[str]
    ready_for_inference: bool


# ── /predict ───────────────────────────────────────────────────────────────────

class PredictRequest(BaseModel):
    features: RawFeatures


class PredictResponse(BaseModel):
    probability: float = Field(..., description="Default probability 0–1")
    risk_band:   str   = Field(..., description="HIGH | LOW")
    threshold:   float = Field(..., description="Decision cutoff used")
    risk_score:  int   = Field(..., description="0–100 score (100 = most risky)")
    verdict:     str   = Field(..., description="Human-readable summary")


# ── /explain ───────────────────────────────────────────────────────────────────

class ExplainRequest(BaseModel):
    features: RawFeatures


# ── /demo ──────────────────────────────────────────────────────────────────────

class DemoRequest(BaseModel):
    row_index: int = Field(0, ge=0, description="Row index from LendingClub dataset")
