import argparse
import joblib
import pandas as pd
from pathlib import Path
from src.data.validator import load_and_validate
from src.ml.config import FEATURES

def predict_file(input_path, output_path):
    model = joblib.load("models/failure_risk_model.joblib")
    df = load_and_validate(input_path)
    X = df[FEATURES]
    df["failure_risk_probability"] = model.predict_proba(X)[:, 1]
    df["predicted_failure_risk"] = model.predict(X)
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, index=False)
    return df

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", default="reports/predictions.csv")
    args = parser.parse_args()
    predict_file(args.input, args.output)
    print(f"Predictions saved to {args.output}")
