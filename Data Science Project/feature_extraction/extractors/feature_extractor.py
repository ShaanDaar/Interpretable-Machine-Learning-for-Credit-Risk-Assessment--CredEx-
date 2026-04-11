"""
feature_extractor.py
---------------------
Extracts the 13 LendingClub features from the 3 generated PDF documents.

Each document has its own dedicated extractor class:
  - LoanApplicationExtractor  → loan_amnt, term, purpose, home_ownership, addr_state
  - PayStubExtractor          → annual_inc, emp_length
  - CreditBureauExtractor     → dti, delinq_2yrs, inq_last_6mths, revol_util, total_acc

All extractors return an ExtractionResult with:
  - value         : extracted & cast Python value
  - raw_text      : the matched string (for audit)
  - confidence    : 0.0–1.0  (1.0 = exact regex hit, 0.5 = fuzzy fallback, 0.0 = not found)
  - source_doc    : document type
  - page          : page number where found

Additionally, the pipeline now:
  - Extracts the applicant's full name from the document trio
  - Saves per-run output to  extracted_features_<ApplicantName>.json
                          and extracted_features_<ApplicantName>.csv
    (spaces in the name are replaced with underscores; both files land in out_dir)

Usage:
    from extractors.feature_extractor import FullPipelineExtractor

    result = FullPipelineExtractor().extract(paths_dict)
    print(result.features)           # {feature: value}
    print(result.confidence_report)  # {feature: confidence}
    print(result.applicant_name)     # e.g. "David Wilson"

    # Save outputs (JSON + CSV) to a directory:
    result.save(out_dir="./extracted_features")

CLI usage:
    python feature_extractor.py \\
        --loan  path/to/loan_application_run_001.pdf \\
        --stub  path/to/pay_stub_run_001.pdf \\
        --bureau path/to/credit_bureau_run_001.pdf \\
        [--out  ./extracted_features]
"""

import re
import sys
import os
import json
import csv
import argparse
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from dataclasses import dataclass, field
from typing import Any, Optional
import pdfplumber
from feature_schema import FEATURE_SCHEMA, DOCUMENT_FEATURES


# ── Data structures ────────────────────────────────────────────────────────────

@dataclass
class FieldResult:
    feature:    str
    value:      Any
    raw_text:   str
    confidence: float           # 1.0 exact | 0.75 alt-pattern | 0.5 fuzzy | 0.0 missing
    source_doc: str
    page:       int = 1
    warning:    Optional[str] = None


@dataclass
class ExtractionResult:
    features:          dict = field(default_factory=dict)
    confidence_report: dict = field(default_factory=dict)
    field_results:     list = field(default_factory=list)
    missing_features:  list = field(default_factory=list)
    warnings:          list = field(default_factory=list)
    applicant_name:    str  = ""   # populated by FullPipelineExtractor

    def is_ready_for_inference(self, threshold: float = 0.5) -> bool:
        """Returns True only if all features have confidence >= threshold."""
        return all(
            self.confidence_report.get(f, 0.0) >= threshold
            for f in FEATURE_SCHEMA.keys()
        )

    def summary(self) -> str:
        lines = ["\n── Extraction Summary ──────────────────────────────"]
        if self.applicant_name:
            lines.append(f"  Applicant : {self.applicant_name}")
        for feat, val in self.features.items():
            conf = self.confidence_report.get(feat, 0.0)
            schema = FEATURE_SCHEMA[feat]
            unit = schema.get("unit", "")
            bar = "█" * int(conf * 10) + "░" * (10 - int(conf * 10))
            flag = "⚠" if conf < 0.75 else "✓"
            lines.append(f"  {flag} {feat:<20} {str(val):<18} [{bar}] {conf:.0%}  {unit}")
        if self.missing_features:
            lines.append(f"\n  Missing: {self.missing_features}")
        lines.append("────────────────────────────────────────────────────\n")
        return "\n".join(lines)

    # ── Persistence helpers ────────────────────────────────────────────────────

    @staticmethod
    def _safe_filename(name: str) -> str:
        """Convert applicant name to a filesystem-safe string."""
        return re.sub(r"[^\w]", "_", name).strip("_") or "unknown"

    def save(self, out_dir: str = ".") -> dict:
        """
        Write extracted features to:
            <out_dir>/extracted_features_<ApplicantName>.json
            <out_dir>/extracted_features_<ApplicantName>.csv

        Returns a dict with keys 'json' and 'csv' pointing to the saved paths.
        """
        os.makedirs(out_dir, exist_ok=True)
        safe_name = self._safe_filename(self.applicant_name or "unknown")
        base      = os.path.join(out_dir, f"extracted_features_{safe_name}")

        # ── JSON ──────────────────────────────────────────────────────────────
        payload = {
            "applicant_name":    self.applicant_name,
            "features":          self.features,
            "confidence_report": self.confidence_report,
            "missing_features":  self.missing_features,
            "warnings":          self.warnings,
        }
        json_path = f"{base}.json"
        with open(json_path, "w", encoding="utf-8") as fh:
            json.dump(payload, fh, indent=2, default=str)

        # ── CSV ───────────────────────────────────────────────────────────────
        csv_path = f"{base}.csv"
        with open(csv_path, "w", newline="", encoding="utf-8") as fh:
            writer = csv.writer(fh)
            # Header row
            writer.writerow(["applicant_name"] + list(self.features.keys()))
            # Value row
            writer.writerow(
                [self.applicant_name] + [self.features[k] for k in self.features]
            )

        return {"json": json_path, "csv": csv_path}


# ── Utility helpers ────────────────────────────────────────────────────────────

def _extract_pdf_text(pdf_path: str) -> list[str]:
    """Return list of text strings, one per page."""
    pages = []
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            text = page.extract_text() or ""
            pages.append(text)
    return pages


def _try_patterns(text: str, patterns: list[str]) -> tuple[Optional[str], float]:
    """
    Try patterns in order; return (match_group_1, confidence).
    First pattern = confidence 1.0, subsequent = 0.75.
    """
    for i, pat in enumerate(patterns):
        m = re.search(pat, text, re.IGNORECASE)
        if m:
            return m.group(1).strip(), (1.0 if i == 0 else 0.75)
    return None, 0.0


def _cast(raw: str, dtype: str) -> Any:
    if dtype == "float":
        return float(raw.replace(",", ""))
    if dtype == "int":
        return int(raw.replace(",", ""))
    return raw.strip()


def _validate(feature: str, value: Any) -> Optional[str]:
    """Return a warning string if the value fails schema validation."""
    schema = FEATURE_SCHEMA[feature]
    if "min" in schema and value < schema["min"]:
        return f"{feature}: value {value} below min {schema['min']}"
    if "max" in schema and value > schema["max"]:
        return f"{feature}: value {value} above max {schema['max']}"
    if "choices" in schema:
        choices_lower = [c.lower() for c in schema["choices"]]
        check = str(value).lower().strip()
        if check not in choices_lower:
            return f"{feature}: '{value}' not in allowed choices {schema['choices']}"
    return None


# ── Name extractor ─────────────────────────────────────────────────────────────

# Patterns tried across all three document types (most specific first)
_NAME_PATTERNS = [
    # Loan application — labelled field
    r"Full\s+Name[:\s]+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)+)",
    # Pay stub — "Employee Name:" label
    r"Employee\s+Name[:\s]+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)+)",
    # Credit bureau — "Full Name:" label
    r"Full\s+Name[:\s]+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)+)",
    # Generic fallback: any "Name: <Firstname Lastname>" line
    r"\bName[:\s]+([A-Z][a-z]+\s+[A-Z][a-z]+)",
]

def _extract_name(pages_text: list[str]) -> str:
    """Return the applicant's full name from a page-text list, or '' if not found."""
    full_text = "\n".join(pages_text)
    for pat in _NAME_PATTERNS:
        m = re.search(pat, full_text)
        if m:
            return m.group(1).strip()
    return ""


# ── Base extractor ─────────────────────────────────────────────────────────────

class BaseExtractor:
    doc_type: str = ""

    def _make_result(self, feature: str, pages_text: list[str],
                     extra_patterns: list[str] = None) -> FieldResult:
        schema = FEATURE_SCHEMA[feature]
        full_text = "\n".join(pages_text)

        patterns = [schema["pattern"]]
        if extra_patterns:
            patterns += extra_patterns

        raw, conf = _try_patterns(full_text, patterns)

        if raw is None:
            return FieldResult(
                feature=feature, value=None, raw_text="", confidence=0.0,
                source_doc=self.doc_type,
                warning=f"MISSING: Could not extract '{feature}' from {self.doc_type}"
            )

        try:
            value = _cast(raw, schema["dtype"])
        except (ValueError, TypeError):
            return FieldResult(
                feature=feature, value=None, raw_text=raw, confidence=0.0,
                source_doc=self.doc_type,
                warning=f"CAST_ERROR: Could not cast '{raw}' to {schema['dtype']}"
            )

        warning = _validate(feature, value)
        return FieldResult(
            feature=feature, value=value, raw_text=raw,
            confidence=conf, source_doc=self.doc_type, warning=warning
        )


# ── Document-specific extractors ───────────────────────────────────────────────

class LoanApplicationExtractor(BaseExtractor):
    doc_type = "loan_application"

    _ALT = {
        "loan_amnt": [
            r"Amount\s+Requested[:\s]*\$?([\d,]+(?:\.\d{2})?)",
            r"Loan\s+Amount[:\s]*\$?([\d,]+(?:\.\d{2})?)",
        ],
        "term": [
            r"Term[:\s]*(36|60)\s*months",
            r"(36|60)\s*months",
        ],
        "purpose": [
            r"Purpose[:\s]*([a-z_]+(?:_[a-z]+)*)",
            r"Loan\s+Purpose[:\s]*([a-zA-Z _]+?)(?:\n|$)",
        ],
        "home_ownership": [
            r"Ownership[:\s]*(MORTGAGE|RENT|OWN|OTHER|NONE|ANY)",
        ],
        "addr_state": [
            r"\bState[:\s]+([A-Z]{2})\b",
            r"[A-Z][a-z]+,\s+([A-Z]{2})\s+\d{5}",
        ],
    }

    def extract(self, pdf_path: str) -> tuple[list[FieldResult], str]:
        """Returns (field_results, applicant_name)."""
        pages = _extract_pdf_text(pdf_path)
        name  = _extract_name(pages)
        results = []
        for feature in DOCUMENT_FEATURES["loan_application"]:
            res = self._make_result(feature, pages, self._ALT.get(feature, []))

            if feature == "purpose" and res.value:
                res.value = res.value.lower().replace(" ", "_").strip()
                res.warning = _validate(feature, res.value)

            if feature == "term" and res.value:
                v = str(res.value).strip()
                if not v.endswith("months"):
                    res.value = f"{v} months"
                res.warning = _validate(feature, res.value)

            results.append(res)
        return results, name


class PayStubExtractor(BaseExtractor):
    doc_type = "pay_stub"

    _ALT = {
        "annual_inc": [
            r"Annual\s+Income[:\s]*\$?([\d,]+(?:\.\d{2})?)",
            r"Gross\s+Annual[:\s]*\$?([\d,]+(?:\.\d{2})?)",
            r"Yearly\s+(?:Gross\s+)?(?:Income|Salary)[:\s]*\$?([\d,]+(?:\.\d{2})?)",
        ],
        "emp_length": [
            r"Length\s+of\s+Employment[:\s]*([<\d+ ]+years?)",
            r"Tenure[:\s]*([<\d+ ]+years?)",
            r"Employed\s+Since[:\s]*.+?\((\d+\+?\s+years?)\)",
        ],
    }

    def extract(self, pdf_path: str) -> tuple[list[FieldResult], str]:
        """Returns (field_results, applicant_name)."""
        pages = _extract_pdf_text(pdf_path)
        name  = _extract_name(pages)
        results = []
        for feature in DOCUMENT_FEATURES["pay_stub"]:
            res = self._make_result(feature, pages, self._ALT.get(feature, []))

            if feature == "emp_length" and res.value:
                res.value = re.sub(r"\s+", " ", str(res.value)).strip()

            results.append(res)
        return results, name


class CreditBureauExtractor(BaseExtractor):
    doc_type = "credit_bureau"

    _ALT = {
        "dti": [
            r"DTI[:\s]*([\d]+\.[\d]+)%?",
            r"Debt\s+Ratio[:\s]*([\d]+\.[\d]+)%?",
        ],
        "delinq_2yrs": [
            r"Delinquencies[:\s]*(\d+)",
            r"Late\s+Payments\s*\(24\s*mo\)[:\s]*(\d+)",
        ],
        "inq_last_6mths": [
            r"Inquiries\s*\(Last 6 Months\)[:\s]*(\d+)",
            r"Hard\s+Inquiries[:\s]*(\d+)",
            r"Credit\s+Inquiries[:\s]*(\d+)",
        ],
        "revol_util": [
            r"Utilization[:\s]*([\d]+\.?[\d]*)%?",
            r"Revolving\s+Balance\s+Rate[:\s]*([\d]+\.?[\d]*)%?",
        ],
        "total_acc": [
            r"Total\s+Accounts[:\s]*(\d+)",
            r"Number\s+of\s+Accounts[:\s]*(\d+)",
        ],
    }

    def extract(self, pdf_path: str) -> tuple[list[FieldResult], str]:
        """Returns (field_results, applicant_name)."""
        pages = _extract_pdf_text(pdf_path)
        name  = _extract_name(pages)
        results = []
        for feature in DOCUMENT_FEATURES["credit_bureau"]:
            res = self._make_result(feature, pages, self._ALT.get(feature, []))
            results.append(res)
        return results, name


# ── Full pipeline orchestrator ─────────────────────────────────────────────────

class FullPipelineExtractor:
    """
    Orchestrates all three extractors, merges results into one ExtractionResult,
    and optionally saves per-run output files named after the applicant.

    Args:
        paths   : dict with keys 'loan_application', 'pay_stub', 'credit_bureau'
                  mapping to PDF file paths.
        save    : if True, write JSON + CSV to out_dir automatically after extraction.
        out_dir : directory for saved output files (default: './extracted_features').

    Name resolution priority
    ------------------------
    1. Loan application  (most structured / reliable)
    2. Pay stub          (fallback)
    3. Credit bureau     (last resort)
    """

    def __init__(self):
        self.extractors = {
            "loan_application": LoanApplicationExtractor(),
            "pay_stub":         PayStubExtractor(),
            "credit_bureau":    CreditBureauExtractor(),
        }

    def extract(self,
                paths:   dict,
                save:    bool = False,
                out_dir: str  = "./extracted_features") -> ExtractionResult:

        result = ExtractionResult()
        all_field_results: list[FieldResult] = []

        # Name candidates collected in priority order
        name_candidates: list[str] = []

        for doc_type, extractor in self.extractors.items():
            pdf_path = paths.get(doc_type)
            if not pdf_path or not os.path.exists(pdf_path):
                for feat in DOCUMENT_FEATURES[doc_type]:
                    all_field_results.append(FieldResult(
                        feature=feat, value=None, raw_text="",
                        confidence=0.0, source_doc=doc_type,
                        warning=f"FILE_MISSING: {doc_type} PDF not provided"
                    ))
                continue

            doc_results, name_from_doc = extractor.extract(pdf_path)
            all_field_results.extend(doc_results)
            if name_from_doc:
                name_candidates.append(name_from_doc)

        # Resolve applicant name (first non-empty candidate wins)
        result.applicant_name = name_candidates[0] if name_candidates else "unknown"

        # Build final dicts
        for fr in all_field_results:
            result.field_results.append(fr)
            result.features[fr.feature]          = fr.value
            result.confidence_report[fr.feature] = fr.confidence
            if fr.warning:
                result.warnings.append(fr.warning)
            if fr.value is None:
                result.missing_features.append(fr.feature)

        if save:
            saved = result.save(out_dir=out_dir)
            print(f"  Saved → {saved['json']}")
            print(f"  Saved → {saved['csv']}")

        return result


# ── CLI entry point ────────────────────────────────────────────────────────────

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description=(
            "Extract LendingClub features from a trio of PDFs and save "
            "per-applicant JSON + CSV output."
        )
    )
    parser.add_argument("--loan",   required=True, help="Path to loan_application PDF.")
    parser.add_argument("--stub",   required=True, help="Path to pay_stub PDF.")
    parser.add_argument("--bureau", required=True, help="Path to credit_bureau PDF.")
    parser.add_argument(
        "--out", default="./extracted_features",
        help="Output directory for extracted_features_<Name>.json/.csv  (default: ./extracted_features)"
    )
    args = parser.parse_args()

    paths = {
        "loan_application": args.loan,
        "pay_stub":         args.stub,
        "credit_bureau":    args.bureau,
    }

    extractor = FullPipelineExtractor()
    result    = extractor.extract(paths, save=True, out_dir=args.out)

    print(result.summary())
    if result.is_ready_for_inference():
        print("  ✓ All features extracted — ready for inference.\n")
    else:
        print("  ⚠ Some features are below confidence threshold — review warnings.\n")