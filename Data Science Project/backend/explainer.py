"""
services/explainer.py
---------------------
Generates two types of explanations for a single prediction:

1. Feature contributions (SHAP-style)
   Measures how much each feature pushes the probability up or down
   from the model's baseline. Uses feature perturbation — zeroing each
   scaled feature and measuring the probability change. Works with any
   sklearn estimator without requiring the shap library.

2. LIME-style weights
   Generates human-readable condition strings with directional weights,
   describing which feature ranges drove the prediction.

Both use only sklearn and numpy — no shap or lime library required.
"""

import numpy as np
import pandas as pd
from typing import Optional


class CreditRiskExplainer:

    # Natural-language display names for each feature
    LABELS = {
        "loan_amnt":      "Loan amount",
        "annual_inc":     "Annual income",
        "dti":            "Debt-to-income ratio",
        "delinq_2yrs":    "Delinquencies (2 yrs)",
        "inq_last_6mths": "Credit inquiries (6 mo)",
        "revol_util":     "Revolving utilization",
        "total_acc":      "Total accounts",
        "loan_to_income": "Loan-to-income ratio",
        "has_delinq":     "Has delinquency flag",
        "high_revol_util":"High utilization flag",
        "inq_pressure":   "Inquiry pressure",
        "term":           "Loan term",
        "emp_length":     "Employment length",
        "home_ownership": "Home ownership",
        "purpose":        "Loan purpose",
        "addr_state":     "State",
    }

    def __init__(self, predictor):
        """
        Args:
            predictor: CreditRiskPredictor instance (already loaded).
        """
        self.predictor  = predictor
        self.model      = predictor.model
        self.feat_names = predictor.feat_names

    # ── Core contribution engine ────────────────────────────────────────────────

    def _compute_contributions(self, X: np.ndarray) -> list[dict]:
        """
        For each feature, zero it out in the scaled space and measure
        the change in predicted probability. The delta is the contribution.

        Positive delta  → feature increases default risk
        Negative delta  → feature decreases default risk (protective)
        """
        baseline = float(self.model.predict_proba(X)[0][1])
        contributions = []

        for i, feat in enumerate(self.feat_names):
            X_perturbed = X.copy()
            X_perturbed[0, i] = 0.0    # zero = mean in standardised space
            perturbed = float(self.model.predict_proba(X_perturbed)[0][1])
            delta = baseline - perturbed
            contributions.append({
                "feature":      feat,
                "contribution": round(delta, 5),
            })

        # Sort by absolute impact
        contributions.sort(key=lambda x: abs(x["contribution"]), reverse=True)

        for rank, c in enumerate(contributions, start=1):
            c["rank"]      = rank
            c["direction"] = "risk" if c["contribution"] > 0 else "safe"

        return contributions, baseline

    # ── LIME-style human-readable conditions ───────────────────────────────────

    def _lime_conditions(self, raw: dict, contributions: list[dict]) -> list[dict]:
        """
        Turn top feature contributions into readable conditions with weights.
        """
        lime_weights = []
        for c in contributions[:8]:
            feat   = c["feature"]
            val    = raw.get(feat)
            weight = c["contribution"]
            label  = self.LABELS.get(feat, feat)

            # Build a human-readable condition string
            if feat == "term":
                cond = f"Loan term is {val}"
            elif feat == "dti":
                cond = f"DTI is {val:.1f}%" if isinstance(val, float) else f"DTI: {val}"
            elif feat == "revol_util":
                cond = f"Revolving utilization is {val:.1f}%"
            elif feat == "annual_inc":
                cond = f"Annual income is ${val:,.0f}" if isinstance(val, (int,float)) else f"Income: {val}"
            elif feat == "loan_amnt":
                cond = f"Loan amount is ${val:,.0f}" if isinstance(val, (int,float)) else f"Amount: {val}"
            elif feat == "loan_to_income":
                cond = f"Loan-to-income ratio is {val:.3f}" if isinstance(val, float) else f"L/I: {val}"
            elif feat == "delinq_2yrs":
                cond = f"{'No delinquencies' if val == 0 else str(int(val)) + ' delinquency(ies)'} in 2 yrs"
            elif feat == "inq_last_6mths":
                cond = f"{int(val) if isinstance(val, float) else val} credit inquiry(ies) in 6 mo"
            elif feat == "home_ownership":
                cond = f"Home ownership: {val}"
            elif feat == "purpose":
                cond = f"Purpose: {str(val).replace('_',' ')}"
            elif feat == "emp_length":
                cond = f"Employed for {val}"
            elif feat == "total_acc":
                cond = f"{int(val) if isinstance(val, float) else val} total credit accounts"
            elif feat == "has_delinq":
                cond = "Has at least one delinquency" if val else "No delinquencies recorded"
            elif feat == "high_revol_util":
                cond = "Utilization above 75%" if val else "Utilization within normal range"
            elif feat == "inq_pressure":
                cond = f"Inquiry-to-account ratio: {val:.3f}" if isinstance(val, float) else str(val)
            else:
                cond = f"{label}: {val}"

            lime_weights.append({
                "condition": cond,
                "weight":    round(weight, 5),
                "direction": "risk" if weight > 0 else "safe",
            })

        return lime_weights

    # ── Counterfactual ─────────────────────────────────────────────────────────

    def _counterfactual(self, raw: dict, prediction: dict) -> Optional[str]:
        """
        If HIGH risk: suggest the single most impactful change that would
        flip the decision. Simple but actionable for a loan officer.
        """
        if prediction["risk_band"] != "HIGH":
            return None

        # Try reducing DTI
        if raw.get("dti", 999) > 20:
            mod = dict(raw)
            mod["dti"] = 15.0
            result = self.predictor.predict(mod)
            if result["risk_band"] == "LOW":
                return (f"If the applicant's debt-to-income ratio were reduced to 15% "
                        f"(currently {raw['dti']:.1f}%), the model would classify this as LOW risk.")

        # Try shorter term
        if str(raw.get("term", "")).strip() == "60 months":
            mod = dict(raw)
            mod["term"] = "36 months"
            result = self.predictor.predict(mod)
            if result["risk_band"] == "LOW":
                return ("If the loan term were changed to 36 months instead of 60 months, "
                        "the model would classify this as LOW risk.")

        # Try lower loan amount
        if raw.get("loan_amnt", 0) > 15000:
            mod = dict(raw)
            mod["loan_amnt"] = raw["loan_amnt"] * 0.6
            result = self.predictor.predict(mod)
            if result["risk_band"] == "LOW":
                reduced = mod["loan_amnt"]
                return (f"If the loan amount were reduced to ${reduced:,.0f} "
                        f"(60% of requested amount), the model would classify this as LOW risk.")

        return ("No single simple change was found to flip the decision. "
                "A combination of lower DTI, shorter term, or smaller loan amount is recommended.")

    # ── Public interface ───────────────────────────────────────────────────────

    def explain(self, raw_features: dict, prediction: dict) -> dict:
        """
        Args:
            raw_features: dict with the 12 LendingClub feature keys.
            prediction:   output of CreditRiskPredictor.predict().

        Returns:
            Full explanation dict matching ExplainResponse schema.
        """
        # Get preprocessed array
        X = self.predictor.predict_proba_array(raw_features)

        # Compute contributions
        contributions_raw, base_prob = self._compute_contributions(X)

        # Attach actual feature values for display
        engineered = self.predictor._engineer(raw_features)
        for c in contributions_raw:
            c["value"] = engineered.get(c["feature"])

        # LIME conditions
        lime_weights = self._lime_conditions(engineered, contributions_raw)

        # Natural-language top factors
        risk_factors = [
            f"{self.LABELS.get(c['feature'], c['feature'])} "
            f"(+{c['contribution']:.3f} risk impact)"
            for c in contributions_raw if c["direction"] == "risk"
        ][:3]

        safe_factors = [
            f"{self.LABELS.get(c['feature'], c['feature'])} "
            f"({c['contribution']:.3f} risk reduction)"
            for c in contributions_raw if c["direction"] == "safe"
        ][:3]

        counterfactual = self._counterfactual(raw_features, prediction)

        return {
            "base_probability": round(base_prob, 4),
            "contributions":    contributions_raw,
            "top_risk_factors": risk_factors,
            "top_safe_factors": safe_factors,
            "lime_weights":     lime_weights,
            "counterfactual":   counterfactual,
        }


# Singleton
explainer: CreditRiskExplainer = None


def load_explainer(predictor):
    global explainer
    explainer = CreditRiskExplainer(predictor)
    return explainer
