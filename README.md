## Screenshots

# TelecomVision AI

A Windows desktop prototype that monitors telecom network KPIs and uses machine learning to flag failure risk and unusual readings.

## Features
- Company login with user roles and audit log
- CSV/Excel import and manual KPI entry
- Live monitoring with alerts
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

### Sign in
![Sign in](screenshots/sign-in.png)

### Dashboard
![Dashboard](screenshots/dashboard.png)

### Data import
![Data import](screenshots/import.png)

### Manual KPI entry
![Manual entry](screenshots/manual-entry.png)

### Failure prediction
![Failure prediction](screenshots/prediction.png)

### Anomaly detection
![Anomaly detection](screenshots/anomaly.png)

### Live monitoring
![Live monitoring](screenshots/live.png)

### Forecast and coverage
![Forecast and coverage](screenshots/forecast.png)

### Team and audit
![Team and audit](screenshots/team-audit.png)

### Reports
![Reports](screenshots/reports.png)

### Settings
![Settings](screenshots/settings.png)
