from pathlib import Path
import numpy as np
import pandas as pd

def generate_dataset(output_path="dataset/sample_network_data.csv", rows=5000, random_state=42):
    rng = np.random.default_rng(random_state)
    latency = rng.gamma(2.2, 22, rows).clip(5, 400)
    loss = rng.beta(1.2, 18, rows) * 12
    jitter = rng.gamma(2, 5, rows).clip(0, 100)
    throughput = rng.normal(85, 25, rows).clip(1, 200)
    utilization = rng.normal(65, 18, rows).clip(1, 100)
    signal = rng.normal(-85, 10, rows).clip(-120, -45)
    risk_score = (latency > 100).astype(int) + (loss > 2.5).astype(int) + (jitter > 25).astype(int) + (utilization > 90).astype(int) + (signal < -105).astype(int)
    probability = np.clip(0.05 + risk_score * 0.18, 0.02, 0.95)
    failure = (rng.random(rows) < probability).astype(int)
    df = pd.DataFrame({
        "timestamp": pd.date_range("2026-01-01", periods=rows, freq="5min").astype(str),
        "site_id": [f"SITE-{i%100+1:03d}" for i in range(rows)],
        "latency_ms": latency.round(2),
        "packet_loss_percent": loss.round(2),
        "jitter_ms": jitter.round(2),
        "throughput_mbps": throughput.round(2),
        "bandwidth_utilization_percent": utilization.round(2),
        "signal_quality_db": signal.round(2),
        "failure": failure
    })
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, index=False)
    return df
