
import pandas as pd
from pathlib import Path
from sklearn.ensemble import IsolationForest

FEATURES = [
    "latency_ms",
    "packet_loss_percent",
    "jitter_ms",
    "throughput_mbps",
    "bandwidth_utilization_percent",
    "signal_quality_db"
]


def detect_anomalies(input_file, output_file="reports/anomaly_results.csv"):
    # Load telecom network data
    data = pd.read_csv(input_file)

    # Check required KPI columns
    missing = [col for col in FEATURES if col not in data.columns]

    if missing:
        raise ValueError(f"Missing KPI columns: {missing}")

    # Train Isolation Forest
    model = IsolationForest(
        n_estimators=100,
        contamination=0.05,
        random_state=42
    )

    predictions = model.fit_predict(data[FEATURES])

    # Save anomaly results
    data["anomaly_status"] = [
        "Anomaly" if value == -1 else "Normal"
        for value in predictions
    ]

    data["anomaly_score"] = model.decision_function(data[FEATURES])

    Path(output_file).parent.mkdir(
        parents=True, exist_ok=True
    )

    data.to_csv(output_file, index=False)

    anomaly_count = (predictions == -1).sum()

    print("Telecom Anomaly Detection Completed!")
    print("Total records:", len(data))
    print("Anomalies detected:", anomaly_count)
    print("Normal records:", len(data) - anomaly_count)
    print("Results saved to:", output_file)


if __name__ == "__main__":
    detect_anomalies("dataset/sample_network_data.csv")
