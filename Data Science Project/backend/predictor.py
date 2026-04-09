"""
backend/predictor.py
--------------------
Loads trained artifacts once at startup and exposes a predict() method.
"""

import os
import json
import joblib
import numpy as np
import pandas as pd

# Artifacts live in Training/artifacts/ relative to the project root
_ARTIFACTS = os.path.join(os.path.dirname(__file__), "..", "Training", "artifacts")


class CreditRiskPredictor:

    def __init__(self):
        self.model        = joblib.load(os.path.join(_ARTIFACTS, "model.pkl"))
        self.preprocessor = joblib.load(os.path.join(_ARTIFACTS, "preprocessor.pkl"))

        with open(os.path.join(_ARTIFACTS, "threshold.json")) as f:
            self.threshold = json.load(f)["threshold"]

        with open(os.path.join(_ARTIFACTS, "feature_names.json")) as f:
            self.feat_names = json.load(f)["features"]

    def _engineer(self, raw: dict) -> dict:
        f = dict(raw)
        f["loan_to_income"]  = f["loan_amnt"]      / (f["annual_inc"]  + 1)
        f["has_delinq"]      = int(f["delinq_2yrs"] > 0)
        f["high_revol_util"] = int(f["revol_util"]  > 75)
        f["inq_pressure"]    = f["inq_last_6mths"]  / (f["total_acc"]  + 1)
        return f

    def predict(self, raw_features: dict) -> dict:
        engineered = self._engineer(raw_features)
        df = pd.DataFrame([engineered])[self.feat_names]
        X  = self.preprocessor.transform(df)

        prob       = float(self.model.predict_proba(X)[0][1])
        risk_score = int(round(prob * 100))
        risk_band  = "HIGH" if prob >= self.threshold else "LOW"

        if prob >= 0.70:
            verdict = "High likelihood of default. Loan not recommended."
        elif prob >= self.threshold:
            verdict = "Elevated default risk. Careful review advised."
        elif prob >= 0.25:
            verdict = "Moderate risk. Acceptable with standard conditions."
        else:
            verdict = "Low default risk. Loan appears creditworthy."

        return {
            "probability": round(prob, 4),
            "risk_band":   risk_band,
            "threshold":   round(self.threshold, 4),
            "risk_score":  risk_score,
            "verdict":     verdict,
        }

    def predict_proba_array(self, raw_features: dict) -> np.ndarray:
        engineered = self._engineer(raw_features)
        df = pd.DataFrame([engineered])[self.feat_names]
        return self.preprocessor.transform(df)


# Singleton
predictor: CreditRiskPredictor = None


def load_predictor():
    global predictor
    predictor = CreditRiskPredictor()
    return predictor
