"""
train.py
--------
Phase 2 — Model Training Pipeline

Trains two models on the LendingClub dataset:
  1. HistGradientBoostingClassifier  (primary — sklearn's XGBoost equivalent)
  2. LogisticRegression              (baseline — interpretable by default)

Serializes 4 artifacts into training/artifacts/:
  model.pkl            — primary trained model
  baseline_model.pkl   — logistic regression baseline
  preprocessor.pkl     — fitted ColumnTransformer (scaler + encoder)
  feature_names.json   — ordered feature list the model expects
  threshold.json       — optimal decision threshold from ROC analysis
  training_report.json — full metrics, CV scores, feature importances

Usage:
    python train.py --csv path/to/data.csv
    python train.py --csv path/to/data.csv --artifacts ./my_artifacts
"""

import os
import json
import argparse
import warnings
import joblib
import numpy as np
import pandas as pd
warnings.filterwarnings("ignore")

from sklearn.ensemble         import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model     import LogisticRegression
from sklearn.preprocessing    import StandardScaler, OrdinalEncoder, LabelEncoder
from sklearn.compose          import ColumnTransformer
from sklearn.pipeline         import Pipeline
from sklearn.model_selection  import train_test_split, StratifiedKFold, cross_val_score
from sklearn.metrics          import (
    roc_auc_score, accuracy_score, f1_score, precision_score,
    recall_score, classification_report, roc_curve, confusion_matrix
)

# ── Constants ──────────────────────────────────────────────────────────────────

TARGET   = "loan_status"
CSV_PATH = r"Dataset\lendingclub_100k_project_subset.csv"

# Exact column order the model and extractor agree on
NUMERIC_FEATURES = [
    "loan_amnt", "annual_inc", "dti",
    "delinq_2yrs", "inq_last_6mths", "revol_util", "total_acc",
]
CATEGORICAL_FEATURES = [
    "term", "emp_length", "home_ownership", "purpose", "addr_state",
]
ALL_FEATURES = NUMERIC_FEATURES + CATEGORICAL_FEATURES   # order matters

# Ordinal mappings (preserve natural ordering where it exists)
EMP_LENGTH_ORDER = [
    "< 1 year", "1 year", "2 years", "3 years", "4 years",
    "5 years",  "6 years", "7 years", "8 years", "9 years", "10+ years",
]
TERM_ORDER = ["36 months", "60 months"]


# ── Step 1: Load & clean ───────────────────────────────────────────────────────

def load_and_clean(csv_path: str) -> pd.DataFrame:
    print("\n[1/6] Loading and cleaning data...")
    df = pd.read_csv(csv_path)

    # Strip whitespace from string columns
    for col in CATEGORICAL_FEATURES:
        df[col] = df[col].astype(str).str.strip()

    # Validate expected columns
    missing = [c for c in ALL_FEATURES + [TARGET] if c not in df.columns]
    if missing:
        raise ValueError(f"Missing columns: {missing}")

    print(f"      Rows: {len(df):,}   |   Target balance: "
          f"{df[TARGET].value_counts().to_dict()}")
    print(f"      Nulls: {df[ALL_FEATURES].isnull().sum().sum()} total")
    return df


# ── Step 2: Feature engineering ───────────────────────────────────────────────

def engineer_features(df: pd.DataFrame) -> pd.DataFrame:
    """Add derived features on top of the base 12."""
    print("\n[2/6] Engineering features...")

    # Income-to-loan ratio — how large is the loan relative to income?
    df["loan_to_income"]    = df["loan_amnt"] / (df["annual_inc"] + 1)

    # Delinquency flag — binary version
    df["has_delinq"]        = (df["delinq_2yrs"] > 0).astype(int)

    # High utilization flag
    df["high_revol_util"]   = (df["revol_util"] > 75).astype(int)

    # Credit inquiry pressure
    df["inq_pressure"]      = df["inq_last_6mths"] / (df["total_acc"] + 1)

    print(f"      Added 4 derived features. Total: {len(ALL_FEATURES) + 4}")
    return df

def get_all_feature_cols(df: pd.DataFrame):
    """Return numeric and categorical cols after feature engineering."""
    engineered_numeric = ["loan_to_income", "has_delinq",
                          "high_revol_util", "inq_pressure"]
    num_cols = NUMERIC_FEATURES + engineered_numeric
    cat_cols = CATEGORICAL_FEATURES
    return num_cols, cat_cols


# ── Step 3: Preprocessor ──────────────────────────────────────────────────────

def build_preprocessor(num_cols: list, cat_cols: list) -> ColumnTransformer:
    """
    ColumnTransformer:
      - Numeric  → StandardScaler
      - term / emp_length → OrdinalEncoder (preserve order)
      - Other categoricals → OrdinalEncoder (alphabetical, unknown → -1)
    """
    ordinal_ordered_cols  = ["term", "emp_length"]
    ordinal_nominal_cols  = [c for c in cat_cols if c not in ordinal_ordered_cols]

    transformers = [
        ("num", StandardScaler(), num_cols),
        ("ord_ordered", OrdinalEncoder(
            categories=[TERM_ORDER, EMP_LENGTH_ORDER],
            handle_unknown="use_encoded_value",
            unknown_value=-1,
        ), ordinal_ordered_cols),
        ("ord_nominal", OrdinalEncoder(
            handle_unknown="use_encoded_value",
            unknown_value=-1,
        ), ordinal_nominal_cols),
    ]
    return ColumnTransformer(transformers, remainder="drop")


# ── Step 4: Train ─────────────────────────────────────────────────────────────

def train_models(X_train, y_train):
    print("\n[4/6] Training models...")

    # Primary: HistGradientBoostingClassifier
    # sklearn's XGBoost-equivalent — handles missing values, fast, SHAP-compatible
    primary = HistGradientBoostingClassifier(
        max_iter=300,
        max_depth=6,
        learning_rate=0.05,
        min_samples_leaf=20,
        l2_regularization=1.0,
        random_state=42,
        early_stopping=True,
        validation_fraction=0.1,
        n_iter_no_change=20,
        verbose=0,
    )

    # Baseline: Logistic Regression (fast, interpretable coefficients)
    baseline = LogisticRegression(
        max_iter=1000,
        C=1.0,
        solver="lbfgs",
        random_state=42,
    )

    primary.fit(X_train, y_train)
    baseline.fit(X_train, y_train)

    n_iter = getattr(primary, "n_iter_", 300)
    print(f"      HistGB  converged in {n_iter} iterations")
    print(f"      LogReg  fitted (C=1.0)")
    return primary, baseline


# ── Step 5: Evaluate ──────────────────────────────────────────────────────────

def find_optimal_threshold(model, X_val, y_val) -> float:
    """Find threshold that maximises F1 on validation set."""
    probs = model.predict_proba(X_val)[:, 1]
    fpr, tpr, thresholds = roc_curve(y_val, probs)
    f1s = []
    for t in thresholds:
        preds = (probs >= t).astype(int)
        f1s.append(f1_score(y_val, preds, zero_division=0))
    best_idx = int(np.argmax(f1s))
    return float(thresholds[best_idx])


def evaluate(model, X, y, name: str, threshold: float = 0.5) -> dict:
    probs = model.predict_proba(X)[:, 1]
    preds = (probs >= threshold).astype(int)
    return {
        "model":     name,
        "roc_auc":   round(float(roc_auc_score(y, probs)), 4),
        "accuracy":  round(float(accuracy_score(y, preds)), 4),
        "f1":        round(float(f1_score(y, preds)), 4),
        "precision": round(float(precision_score(y, preds, zero_division=0)), 4),
        "recall":    round(float(recall_score(y, preds)), 4),
        "threshold": round(threshold, 4),
    }


def cross_validate(model, X, y, cv=5) -> dict:
    skf = StratifiedKFold(n_splits=cv, shuffle=True, random_state=42)
    auc_scores = cross_val_score(model, X, y, cv=skf, scoring="roc_auc", n_jobs=-1)
    return {
        "cv_auc_mean": round(float(auc_scores.mean()), 4),
        "cv_auc_std":  round(float(auc_scores.std()),  4),
        "cv_scores":   [round(float(s), 4) for s in auc_scores],
    }


def get_feature_importances(model, X_test, y_test, feature_names: list) -> list:
    """
    Permutation importance — model-agnostic, works for HistGB, LogReg, any estimator.
    Measures AUC drop when each feature is randomly shuffled.
    Positive = feature is useful. Negative = feature adds noise.
    """
    from sklearn.inspection import permutation_importance
    sample_size = min(3000, len(y_test))
    rng = np.random.RandomState(42)
    idx = rng.choice(len(y_test), sample_size, replace=False)

    if hasattr(X_test, "iloc"):       # DataFrame
        X_s = X_test.iloc[idx]
        y_s = y_test.iloc[idx]
    else:                             # numpy array
        X_s = X_test[idx]
        y_s = np.array(y_test)[idx]

    pi = permutation_importance(
        model, X_s, y_s,
        scoring="roc_auc", n_repeats=5, random_state=42, n_jobs=-1
    )
    pairs = sorted(
        zip(feature_names, pi.importances_mean.tolist()),
        key=lambda x: x[1], reverse=True
    )
    return [{"feature": f, "importance": round(float(v), 6)} for f, v in pairs]


# ── Step 6: Serialize artifacts ───────────────────────────────────────────────

def serialize_artifacts(primary, baseline, preprocessor,
                         feature_names, threshold, report, out_dir):
    print(f"\n[6/6] Serializing artifacts -> {out_dir}/")
    os.makedirs(out_dir, exist_ok=True)

    joblib.dump(primary,      os.path.join(out_dir, "model.pkl"))
    joblib.dump(baseline,     os.path.join(out_dir, "baseline_model.pkl"))
    joblib.dump(preprocessor, os.path.join(out_dir, "preprocessor.pkl"))

    with open(os.path.join(out_dir, "feature_names.json"), "w") as f:
        json.dump({"features": feature_names, "target": TARGET}, f, indent=2)

    with open(os.path.join(out_dir, "threshold.json"), "w") as f:
        json.dump({"threshold": threshold,
                   "note": "Optimal F1 threshold from validation set"}, f, indent=2)

    with open(os.path.join(out_dir, "training_report.json"), "w") as f:
        json.dump(report, f, indent=2)

    sizes = {}
    for fname in os.listdir(out_dir):
        fpath = os.path.join(out_dir, fname)
        sizes[fname] = f"{os.path.getsize(fpath)/1024:.1f} KB"

    for fname, size in sorted(sizes.items()):
        print(f"      {fname:<30} {size}")


# ── Main ───────────────────────────────────────────────────────────────────────

def run(csv_path: str, artifacts_dir: str):
    print("=" * 60)
    print("  CREDIT RISK MODEL — TRAINING PIPELINE")
    print("=" * 60)

    # 1. Load
    df = load_and_clean(csv_path)

    # 2. Feature engineering
    df = engineer_features(df)
    num_cols, cat_cols = get_all_feature_cols(df)
    feature_names = num_cols + cat_cols   # final ordered list

    X = df[feature_names]
    y = df[TARGET]

    # 3. Split
    print("\n[3/6] Splitting data (70 train / 15 val / 15 test)...")
    X_tv, X_test, y_tv, y_test = train_test_split(
        X, y, test_size=0.15, stratify=y, random_state=42)
    X_train, X_val, y_train, y_val = train_test_split(
        X_tv, y_tv, test_size=0.1765, stratify=y_tv, random_state=42)
    print(f"      Train: {len(X_train):,}  Val: {len(X_val):,}  Test: {len(X_test):,}")

    # 4. Preprocessor
    preprocessor = build_preprocessor(num_cols, cat_cols)
    X_train_t = preprocessor.fit_transform(X_train)
    X_val_t   = preprocessor.transform(X_val)
    X_test_t  = preprocessor.transform(X_test)

    # 5. Train
    primary, baseline = train_models(X_train_t, y_train)

    # 6. Evaluate
    print("\n[5/6] Evaluating models...")
    threshold = find_optimal_threshold(primary, X_val_t, y_val)
    print(f"      Optimal threshold (F1): {threshold:.4f}")

    metrics_primary_val  = evaluate(primary,  X_val_t,  y_val,  "HistGB (val)",  threshold)
    metrics_primary_test = evaluate(primary,  X_test_t, y_test, "HistGB (test)", threshold)
    metrics_base_val     = evaluate(baseline, X_val_t,  y_val,  "LogReg (val)",  0.5)
    metrics_base_test    = evaluate(baseline, X_test_t, y_test, "LogReg (test)", 0.5)

    print("\n  -- Primary model (HistGradientBoosting) --")
    for k, v in metrics_primary_test.items():
        print(f"      {k:<12}: {v}")

    print("\n  -- Baseline model (Logistic Regression) --")
    for k, v in metrics_base_test.items():
        print(f"      {k:<12}: {v}")

    print("\n  -- 5-fold CV (primary, full dataset) --")
    X_all_t = preprocessor.transform(X)
    cv_results = cross_validate(primary, X_all_t, y)
    print(f"      AUC  {cv_results['cv_auc_mean']:.4f} ± {cv_results['cv_auc_std']:.4f}")
    print(f"      Folds: {cv_results['cv_scores']}")

    # Feature importances
    imps = get_feature_importances(primary, X_test_t, y_test, feature_names)
    print("\n  -- Top 10 feature importances --")
    for item in imps[:10]:
        bar = "#" * int(item["importance"] * 200)
        print(f"      {item['feature']:<22} {item['importance']:.4f}  {bar}")

    # Assemble report
    report = {
        "dataset":       {"rows": len(df), "features": len(feature_names),
                          "target_balance": df[TARGET].value_counts().to_dict()},
        "splits":        {"train": len(X_train), "val": len(X_val),
                          "test": len(X_test)},
        "threshold":     threshold,
        "primary_val":   metrics_primary_val,
        "primary_test":  metrics_primary_test,
        "baseline_val":  metrics_base_val,
        "baseline_test": metrics_base_test,
        "cv":            cv_results,
        "feature_importances": imps,
        "feature_names": feature_names,
    }

    # 7. Serialize
    serialize_artifacts(primary, baseline, preprocessor,
                        feature_names, threshold, report, artifacts_dir)

    print("\n" + "=" * 60)
    print(f"  Training complete.")
    print(f"  Primary AUC  : {metrics_primary_test['roc_auc']}")
    print(f"  Baseline AUC : {metrics_base_test['roc_auc']}")
    print(f"  Artifacts    : {artifacts_dir}/")
    print("=" * 60 + "\n")
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Train credit risk model")
    parser.add_argument("--csv",       default=CSV_PATH,
                        help="Path to LendingClub CSV")
    parser.add_argument("--artifacts", default="./artifacts",
                        help="Directory to save model artifacts")
    args = parser.parse_args()
    run(args.csv, args.artifacts)