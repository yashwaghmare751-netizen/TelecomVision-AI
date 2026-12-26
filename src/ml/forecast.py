import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge


def forecast(data, column, steps=12, lags=6):
    """Forecast the average KPI per timestamp. Returns (history, future, mean error)."""
    if column not in data or "timestamp" not in data:
        raise ValueError("Data needs timestamp and KPI columns.")
    values = pd.to_numeric(data[column], errors="coerce")
    times = pd.to_datetime(data["timestamp"], errors="coerce", format="mixed")
    series = values.groupby(times).mean().dropna().to_numpy()
    if len(series) < 30:
        raise ValueError("Forecasting needs at least 30 different timestamps.")
    X = np.array([series[i - lags:i] for i in range(lags, len(series))])
    y = series[lags:]
    cut = int(len(y) * 0.8)  # test on the latest 20%
    error = np.abs(Ridge().fit(X[:cut], y[:cut]).predict(X[cut:]) - y[cut:]).mean()
    model = Ridge().fit(X, y)
    window = list(series[-lags:])
    future = []
    for _ in range(steps):
        future.append(float(model.predict([window[-lags:]])[0]))
        window.append(future[-1])
    return series[-48:].tolist(), future, float(error)


def coverage(data):
    signal = pd.to_numeric(data.get("signal_quality_db"), errors="coerce")
    bands = pd.cut(signal, [-np.inf, -105, -95, -80, np.inf],
                   labels=["Poor", "Fair", "Good", "Excellent"])
    return bands.value_counts().reindex(["Excellent", "Good", "Fair", "Poor"])
