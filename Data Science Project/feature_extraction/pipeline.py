"""
pipeline.py
-----------
End-to-end demo pipeline:
  1. Loads a row from the LendingClub CSV dataset
  2. Generates all 3 fake PDFs for that row
  3. Runs the feature extractor on those PDFs
  4. Compares extracted vs. original values
  5. Saves results to JSON

Usage:
    python pipeline.py --csv path/to/dataset.csv --row 0 --out ./output
    python pipeline.py --csv path/to/dataset.csv --row 5 --out ./output
"""

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

import pandas as pd
from generators.document_generator import generate_all_docs
from extractors.feature_extractor import FullPipelineExtractor
from feature_schema import FEATURE_SCHEMA, TARGET_COLUMN


def load_row(csv_path: str, row_idx: int) -> dict:
    df = pd.read_csv(csv_path)
    if row_idx >= len(df):
        raise ValueError(f"Row {row_idx} out of range (dataset has {len(df)} rows).")
    row = df.iloc[row_idx].to_dict()
    # Remove target — never extracted
    row.pop(TARGET_COLUMN, None)
    # Clean term: strip leading space
    if "term" in row:
        row["term"] = str(row["term"]).strip()
    return row


def compare(original: dict, extracted: dict, confidence: dict) -> list[dict]:
    rows = []
    for feat, schema in FEATURE_SCHEMA.items():
        orig = original.get(feat)
        extr = extracted.get(feat)
        conf = confidence.get(feat, 0.0)

        # Normalize for comparison
        def norm(v):
            if v is None:
                return None
            if schema["dtype"] == "float":
                try:
                    return round(float(v), 4)
                except Exception:
                    return v
            return str(v).strip().lower()

        match = norm(orig) == norm(extr)
        rows.append({
            "feature":    feat,
            "source_doc": schema["doc"],
            "original":   orig,
            "extracted":  extr,
            "confidence": round(conf, 2),
            "match":      match,
        })
    return rows


def run(csv_path: str, row_idx: int, out_dir: str):
    print(f"\n{'='*58}")
    print(f"  Credit Risk Feature Extraction Pipeline")
    print(f"  Dataset row: {row_idx}")
    print(f"{'='*58}")

    # 1. Load original feature values
    print("\n[1/4] Loading dataset row...")
    features = load_row(csv_path, row_idx)
    print(f"  Features loaded: {list(features.keys())}")

    # 2. Generate fake documents
    doc_dir = os.path.join(out_dir, f"row_{row_idx}", "docs")
    print(f"\n[2/4] Generating fake PDF documents → {doc_dir}")
    paths = generate_all_docs(features, out_dir=doc_dir, seed=row_idx)
    for doc_type, path in paths.items():
        size_kb = os.path.getsize(path) / 1024
        print(f"  ✓ {doc_type:<22} {path}  ({size_kb:.1f} KB)")

    # 3. Extract features
    print("\n[3/4] Extracting features from PDFs...")
    extractor = FullPipelineExtractor()
    result = extractor.extract(paths)
    print(result.summary())

    # 4. Compare and save
    print("[4/4] Comparing extracted vs. original values...\n")
    comparison = compare(features, result.features, result.confidence_report)

    exact_matches  = sum(1 for r in comparison if r["match"])
    avg_confidence = sum(r["confidence"] for r in comparison) / len(comparison)

    print(f"  {'FEATURE':<22} {'ORIGINAL':<20} {'EXTRACTED':<20} {'CONF':>6}  {'✓'}")
    print(f"  {'─'*22} {'─'*20} {'─'*20} {'─'*6}  {'─'*5}")
    for row in comparison:
        tick = "✓" if row["match"] else "✗"
        print(f"  {row['feature']:<22} {str(row['original']):<20} "
              f"{str(row['extracted']):<20} {row['confidence']:>5.0%}  {tick}")

    print(f"\n  Exact matches:  {exact_matches}/{len(comparison)}")
    print(f"  Avg confidence: {avg_confidence:.0%}")

    # Save JSON
    json_dir = os.path.join(out_dir, f"row_{row_idx}")
    os.makedirs(json_dir, exist_ok=True)
    out_json = os.path.join(json_dir, "extraction_result.json")
    payload = {
        "row_index":           row_idx,
        "original_features":   features,
        "extracted_features":  result.features,
        "confidence_report":   result.confidence_report,
        "comparison":          comparison,
        "missing_features":    result.missing_features,
        "warnings":            result.warnings,
        "ready_for_inference": result.is_ready_for_inference(),
        "stats": {
            "exact_matches":    exact_matches,
            "total_features":   len(comparison),
            "avg_confidence":   round(avg_confidence, 4),
        },
    }
    with open(out_json, "w") as f:
        json.dump(payload, f, indent=2, default=str)
    print(f"\n  Results saved → {out_json}")
    print(f"\n{'='*58}\n")
    return payload


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Feature Extraction Pipeline")
    parser.add_argument("--csv",  required=True,  help="Path to LendingClub CSV")
    parser.add_argument("--row",  type=int, default=0, help="Dataset row index to process")
    parser.add_argument("--out",  default="./output", help="Output directory")
    args = parser.parse_args()

    run(args.csv, args.row, args.out)