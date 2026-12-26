from pathlib import Path

import joblib
import pandas as pd
from sklearn.ensemble import IsolationForest

from .config import FEATURES
from .data_generator import generate_dataset
from .train_model import train_model

MODEL = Path("models/failure_risk_model.joblib")
SAMPLE = Path("dataset/sample_network_data.csv")


def clean(data):
    missing = [c for c in FEATURES if c not in data.columns]
    if missing:
        raise ValueError(f"Missing KPI columns: {', '.join(missing)}")
    out = data.copy()
    out[FEATURES] = out[FEATURES].apply(pd.to_numeric, errors="coerce")
    out = out.dropna(subset=FEATURES).reset_index(drop=True)
    if out.empty:
        raise ValueError("No rows have all six KPI values.")
    return out


def load_model():
    try:
        model = joblib.load(MODEL)
        model.predict_proba(pd.DataFrame([[0] * len(FEATURES)], columns=FEATURES))
        return model
    except Exception:  # missing model, or saved by another scikit-learn version
        if not SAMPLE.exists():
            generate_dataset(SAMPLE)
        return train_model(SAMPLE)[0]


def predict_risk(data, threshold=0.5):
    out = clean(data)
    probability = load_model().predict_proba(out[FEATURES])[:, 1]
    out.insert(0, "failure_risk", probability.round(3))
    out.insert(1, "risk_level", ["High" if p >= threshold else "Normal" for p in probability])
    return out.sort_values("failure_risk", ascending=False)


def find_anomalies(data, share=0.05):
    out = clean(data)
    if len(out) < 20:
        raise ValueError("Anomaly detection needs at least 20 records.")
    model = IsolationForest(n_estimators=100, contamination=share, random_state=42)
    flags = model.fit_predict(out[FEATURES])
    out.insert(0, "anomaly_status", ["Anomaly" if f == -1 else "Normal" for f in flags])
    out.insert(1, "anomaly_score", model.decision_function(out[FEATURES]).round(4))
    return out.sort_values("anomaly_score")
