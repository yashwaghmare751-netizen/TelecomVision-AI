import joblib
import pandas as pd
from pathlib import Path
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from .config import FEATURES, TARGET

def train_model(data_path="dataset/sample_network_data.csv"):
    df = pd.read_csv(data_path)
    X, y = df[FEATURES], df[TARGET]
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    model = RandomForestClassifier(n_estimators=300, max_depth=5, min_samples_leaf=20, random_state=42, class_weight="balanced")
    model.fit(X_train, y_train)
    Path("models").mkdir(exist_ok=True)
    joblib.dump(model, "models/failure_risk_model.joblib")
    return model, X_test, y_test
