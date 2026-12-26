import pandas as pd

REQUIRED_COLUMNS = [
    "timestamp", "site_id", "latency_ms", "packet_loss_percent",
    "jitter_ms", "throughput_mbps", "bandwidth_utilization_percent",
    "signal_quality_db"
]

def load_and_validate(path):
    suffix = str(path).lower()
    if suffix.endswith(".csv"):
        df = pd.read_csv(path)
    elif suffix.endswith((".xlsx", ".xls")):
        df = pd.read_excel(path)
    else:
        raise ValueError("Please provide a CSV or Excel file.")
    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")
    return df
