# TelecomVision AI

A Windows desktop prototype that monitors telecom network KPIs and uses machine learning to flag failure risk and unusual readings.

## Features
- Company login with user roles and audit log
- CSV/Excel import and manual KPI entry
- Live monitoring with alerts (simulator or REST API)
- Failure risk prediction (Random Forest)
- Anomaly detection (Isolation Forest)
- Forecasting, signal coverage and report export

## Run
```
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe run_app.py
```

## Limitations
The data is simulated. In a single test split the model caught 59% of failures with 23% precision, so it is not suitable for real network decisions.

## Credits
Forecasting and coverage ideas were inspired by [bitarah/telecom-network-monitor](https://github.com/bitarah/telecom-network-monitor).
