"""
Prediction function for the attrition model.
Exposed as a LangGraph tool.
"""

import os
import json
import joblib
import pandas as pd
import numpy as np

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ARTIFACTS_DIR = os.path.join(BASE_DIR, "artifacts")

_model = None
_feature_columns = None
_encoders = None
_defaults = None


def _load_artifacts():
    global _model, _feature_columns, _encoders, _defaults
    if _model is None:
        _model = joblib.load(os.path.join(ARTIFACTS_DIR, "model.pkl"))
        _feature_columns = joblib.load(os.path.join(ARTIFACTS_DIR, "feature_columns.pkl"))
        _encoders = joblib.load(os.path.join(ARTIFACTS_DIR, "encoders.pkl"))
        with open(os.path.join(ARTIFACTS_DIR, "defaults.json")) as f:
            _defaults = json.load(f)


def _encode_value(col, value):
    if col in _encoders:
        le = _encoders[col]
        if isinstance(value, (int, np.integer)):
            return int(value)
        try:
            return int(le.transform([str(value)])[0])
        except ValueError:
            return 0
    return float(value) if value is not None else float(_defaults.get(col, 0))


def predict_attrition(features: dict) -> dict:
    _load_artifacts()

    row = {}
    provided = 0
    missing = 0
    for col in _feature_columns:
        if col in features and features[col] is not None:
            row[col] = _encode_value(col, features[col])
            provided += 1
        else:
            row[col] = float(_defaults.get(col, 0))
            missing += 1

    X = pd.DataFrame([row], columns=_feature_columns)
    pred = int(_model.predict(X)[0])
    proba = float(_model.predict_proba(X)[0][1])

    if proba >= 0.6:
        risk = "High"
    elif proba >= 0.3:
        risk = "Medium"
    else:
        risk = "Low"

    importances = _model.feature_importances_
    top_factors = [n for n, _ in sorted(zip(_feature_columns, importances), key=lambda x: x[1], reverse=True)[:5]]

    return {
        "prediction": "Yes" if pred == 1 else "No",
        "probability": round(proba, 4),
        "risk_level": risk,
        "top_factors": top_factors,
        "provided_features": provided,
        "missing_features": missing,
        "note": "Educational risk assessment only — not a real HR decision.",
    }


if __name__ == "__main__":
    sample = {
        "Age": 29,
        "MonthlyIncome": 3000,
        "OverTime": "Yes",
        "JobSatisfaction": 1,
        "YearsAtCompany": 1,
        "DistanceFromHome": 25,
        "MaritalStatus": "Single",
        "Department": "Sales",
        "JobRole": "Sales Representative",
    }
    print(json.dumps(predict_attrition(sample), indent=2, ensure_ascii=False))