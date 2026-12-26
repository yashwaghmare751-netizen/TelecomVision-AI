# TelecomVision AI

A Windows desktop prototype that monitors telecom network KPIs and uses machine learning to flag failure risk and unusual readings.

## Features
- Company login with user roles and audit log
- CSV/Excel import and manual KPI entry
- Live monitoring with alerts
- Failure risk prediction (Random Forest)
- Anomaly detection (Isolation Forest)
- Forecasting, signal coverage and report export

## Download and run (Windows)
1. Download the `.exe` from [Releases](https://github.com/yashwaghmare751-netizen/TelecomVision-AI/releases/latest).
2. Put it in its own folder, such as `Desktop\TelecomVision`.
3. Double-click it and wait up to 30 seconds.
4. Click **Register new company** to create your account.

Windows may warn you because the app is unsigned. Run it only if you downloaded it from this page and trust it.

## Limitations
The data is simulated. In a single test split the model caught 59% of failures with 23% precision, so it is not suitable for real network decisions.

## Credits
Forecasting and coverage ideas were inspired by [bitarah/telecom-network-monitor](https://github.com/bitarah/telecom-network-monitor).

## Screenshots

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
