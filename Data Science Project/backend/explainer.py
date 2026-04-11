"""
services/explainer.py  —  Phase 4: SHAP + LIME Explainability Engine

SHAP  (Interventional / Marginal approximation)
  φ_i = E[f(x) | x_i = x*_i] - E[f(x)]
  Sum of φ_i ≈ f(x*) - base_value.  Satisfies efficiency axiom.

LIME  (Local Interpretable Model-agnostic Explanations)
  Perturbs the instance, weights samples by proximity,
  fits a local Ridge regression, returns coefficients as weights.
  R² of local model is reported so the loan officer knows how
  reliable the linear approximation is.

Both use background_X.npy (500 preprocessed training rows) loaded once
at startup. No shap/lime library required.
"""

import os, json
import numpy as np
import pandas as pd
import joblib
from sklearn.linear_model import Ridge
from typing import Optional

# Adjust this to wherever YOUR artifacts folder is relative to backend/
_ARTIFACTS = os.path.join(os.path.dirname(__file__), "..", "Training", "artifacts")

LABELS = {
    "loan_amnt":      "Loan amount",
    "annual_inc":     "Annual income",
    "dti":            "Debt-to-income ratio",
    "delinq_2yrs":    "Delinquencies (2 yrs)",
    "inq_last_6mths": "Credit inquiries (6 mo)",
    "revol_util":     "Revolving utilization",
    "total_acc":      "Total accounts",
    "loan_to_income": "Loan-to-income ratio",
    "has_delinq":     "Has delinquency",
    "high_revol_util":"High utilization flag",
    "inq_pressure":   "Inquiry pressure",
    "term":           "Loan term",
    "emp_length":     "Employment length",
    "home_ownership": "Home ownership",
    "purpose":        "Loan purpose",
    "addr_state":     "State",
}


class SHAPExplainer:
    def __init__(self, model, background_X, base_value, feat_names):
        self.model      = model
        self.background = background_X
        self.base_value = base_value
        self.feat_names = feat_names

    def explain(self, X_instance: np.ndarray) -> dict:
        pred_val  = float(self.model.predict_proba(X_instance)[:, 1][0])
        shap_vals = []
        for i, feat in enumerate(self.feat_names):
            X_int = self.background.copy()
            X_int[:, i] = float(X_instance[0, i])
            e_with = float(self.model.predict_proba(X_int)[:, 1].mean())
            shap_vals.append({
                "feature":    feat,
                "label":      LABELS.get(feat, feat),
                "shap_value": round(e_with - self.base_value, 6),
            })

        shap_vals.sort(key=lambda x: abs(x["shap_value"]), reverse=True)
        for rank, s in enumerate(shap_vals, 1):
            s["rank"]      = rank
            s["direction"] = "risk" if s["shap_value"] > 0 else "safe"

        # Waterfall — cumulative path base_value → prediction (top 10 + remainder)
        waterfall = []
        running   = self.base_value
        for s in shap_vals[:10]:
            waterfall.append({
                "feature":    s["label"],
                "shap_value": s["shap_value"],
                "start":      round(running, 5),
                "end":        round(running + s["shap_value"], 5),
                "direction":  s["direction"],
            })
            running += s["shap_value"]
        remainder = sum(s["shap_value"] for s in shap_vals[10:])
        if abs(remainder) > 0.0001:
            waterfall.append({
                "feature":    "Other features",
                "shap_value": round(remainder, 6),
                "start":      round(running, 5),
                "end":        round(running + remainder, 5),
                "direction":  "risk" if remainder > 0 else "safe",
            })

        return {
            "shap_values": shap_vals,
            "base_value":  round(self.base_value, 5),
            "prediction":  round(pred_val, 5),
            "waterfall":   waterfall,
        }


class LIMEExplainer:
    def __init__(self, model, background_X, feat_names, n_samples=500, random_state=42):
        self.model      = model
        self.background = background_X
        self.feat_names = feat_names
        self.n_samples  = n_samples
        self.rng        = np.random.RandomState(random_state)

    def _condition(self, feat, val) -> str:
        try:
            if feat == "term":            return f"Loan term = {val}"
            elif feat == "dti":           return f"DTI = {float(val):.1f}%"
            elif feat == "revol_util":    return f"Revolving utilization = {float(val):.1f}%"
            elif feat == "annual_inc":    return f"Annual income = ${float(val):,.0f}"
            elif feat == "loan_amnt":     return f"Loan amount = ${float(val):,.0f}"
            elif feat == "loan_to_income":return f"Loan-to-income = {float(val):.3f}"
            elif feat == "delinq_2yrs":
                n = int(float(val))
                return f"{'No delinquencies' if n==0 else str(n)+' delinquency(ies)'} in 2 yrs"
            elif feat == "inq_last_6mths":return f"{int(float(val))} inquiry(ies) in 6 months"
            elif feat == "home_ownership":return f"Home ownership: {val}"
            elif feat == "purpose":       return f"Purpose: {str(val).replace('_',' ')}"
            elif feat == "emp_length":    return f"Employed for {val}"
            elif feat == "total_acc":     return f"{int(float(val))} total accounts"
            elif feat == "has_delinq":    return "Has delinquency" if val else "No delinquency"
            elif feat == "high_revol_util":return "Utilization > 75%" if val else "Utilization ≤ 75%"
            elif feat == "inq_pressure":  return f"Inquiry pressure = {float(val):.3f}"
            elif feat == "addr_state":    return f"State: {val}"
            else:                         return f"{LABELS.get(feat,feat)} = {val}"
        except Exception:
            return f"{LABELS.get(feat,feat)} = {val}"

    def explain(self, X_instance: np.ndarray, raw_features: dict) -> dict:
        n    = self.n_samples
        n_bg = len(self.background)
        alphas = self.rng.uniform(0, 1, (n, 1))
        bg_idx = self.rng.choice(n_bg, n, replace=True)
        X_pert = alphas * X_instance + (1 - alphas) * self.background[bg_idx]
        y_pert = self.model.predict_proba(X_pert)[:, 1]

        dists        = np.sqrt(((X_pert - X_instance) ** 2).sum(axis=1))
        kernel_width = np.percentile(dists, 75) + 1e-8
        kern_w       = np.exp(-(dists ** 2) / (2 * kernel_width ** 2))

        local_model = Ridge(alpha=1.0)
        local_model.fit(X_pert, y_pert, sample_weight=kern_w)

        r2         = float(local_model.score(X_pert, y_pert, sample_weight=kern_w))
        local_pred = float(local_model.predict(X_instance)[0])

        lime_weights = []
        for i, (feat, coef) in enumerate(zip(self.feat_names, local_model.coef_)):
            # Multiply regression coefficient by the instance's actual scaled value
            # to get its true additive contribution relative to the local intercept!
            contribution = coef * X_instance[0, i]
            
            lime_weights.append({
                "feature":   feat,
                "label":     LABELS.get(feat, feat),
                "weight":    round(float(contribution), 6),
                "condition": self._condition(feat, raw_features.get(feat)),
                "direction": "risk" if contribution > 0 else "safe",
            })
        lime_weights.sort(key=lambda x: abs(x["weight"]), reverse=True)
        for rank, lw in enumerate(lime_weights, 1):
            lw["rank"] = rank

        return {
            "lime_weights": lime_weights,
            "intercept":   round(float(local_model.intercept_), 6),
            "local_r2":    round(r2, 4),
            "local_pred":  round(local_pred, 5),
        }


class CounterfactualGenerator:
    def __init__(self, predictor):
        self.predictor = predictor

    def generate(self, raw_features: dict, prediction: dict) -> Optional[str]:
        if prediction["risk_band"] != "HIGH":
            return None
        threshold  = prediction["threshold"]
        candidates = []

        # 1 — reduce DTI
        if raw_features.get("dti", 999) > 15:
            for t in [15.0, 20.0, 25.0]:
                r = self.predictor.predict({**raw_features, "dti": t})
                if r["probability"] < threshold:
                    candidates.append((abs(raw_features["dti"]-t),
                        f"Reducing DTI from {raw_features['dti']:.1f}% to {t:.0f}% "
                        f"lowers probability to {r['probability']:.1%} — LOW risk."))
                    break

        # 2 — switch to 36-month term
        if str(raw_features.get("term","")).strip() == "60 months":
            r = self.predictor.predict({**raw_features, "term": "36 months"})
            if r["probability"] < threshold:
                candidates.append((0.5,
                    f"Changing term from 60 to 36 months reduces probability "
                    f"to {r['probability']:.1%} — LOW risk."))

        # 3 — reduce loan amount
        loan = raw_features.get("loan_amnt", 0)
        if loan > 10000:
            for pct in [0.75, 0.60, 0.50]:
                r = self.predictor.predict({**raw_features, "loan_amnt": loan*pct})
                if r["probability"] < threshold:
                    candidates.append((loan*(1-pct),
                        f"Reducing loan amount to ${loan*pct:,.0f} ({int(pct*100)}% of requested) "
                        f"lowers probability to {r['probability']:.1%} — LOW risk."))
                    break

        if not candidates:
            return ("No single change found to flip this decision. "
                    "A combination of lower DTI, shorter term, and smaller loan amount is advised.")

        candidates.sort(key=lambda x: x[0])
        return candidates[0][1]


class CreditRiskExplainer:
    """Master explainer — loaded once at FastAPI startup."""

    def __init__(self, predictor):
        self.predictor  = predictor
        self.model      = predictor.model
        self.feat_names = predictor.feat_names

        self.background = np.load(os.path.join(_ARTIFACTS, "background_X.npy"))

        with open(os.path.join(_ARTIFACTS, "threshold.json")) as f:
            meta = json.load(f)
        self.base_value = meta.get("base_value",
                          float(self.model.predict_proba(self.background)[:,1].mean()))

        self.shap = SHAPExplainer(self.model, self.background, self.base_value, self.feat_names)
        self.lime = LIMEExplainer(self.model, self.background, self.feat_names)
        self.cf   = CounterfactualGenerator(predictor)

    def explain(self, raw_features: dict, prediction: dict) -> dict:
        X_inst   = self.predictor.predict_proba_array(raw_features)
        raw_full = self.predictor._engineer(raw_features)

        shap_result = self.shap.explain(X_inst)
        lime_result = self.lime.explain(X_inst, raw_full)
        counterfactual = self.cf.generate(raw_features, prediction)

        top_risk = [f"{s['label']} (SHAP: +{s['shap_value']:.3f})"
                    for s in shap_result["shap_values"] if s["direction"]=="risk"][:3]
        top_safe = [f"{s['label']} (SHAP: {s['shap_value']:.3f})"
                    for s in shap_result["shap_values"] if s["direction"]=="safe"][:3]

        return {
            "shap":          shap_result,
            "lime":          lime_result,
            "counterfactual":counterfactual,
            "summary": {
                "top_risk_factors": top_risk,
                "top_safe_factors": top_safe,
                "base_value":       shap_result["base_value"],
                "prediction":       shap_result["prediction"],
                "shap_sum":         round(sum(s["shap_value"] for s in shap_result["shap_values"]),5),
            },
        }


explainer: CreditRiskExplainer = None

def load_explainer(predictor) -> CreditRiskExplainer:
    global explainer
    explainer = CreditRiskExplainer(predictor)
    return explainer
