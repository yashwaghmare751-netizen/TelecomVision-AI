import json
import os
import sys
from datetime import datetime

import pandas as pd
from PySide6.QtCore import Qt
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QLabel, QPushButton, QVBoxLayout,
    QHBoxLayout, QGridLayout, QFrame, QStackedWidget, QFileDialog,
    QMessageBox, QLineEdit, QDoubleSpinBox, QTableWidget, QTableWidgetItem,
    QHeaderView, QButtonGroup
)

from src.core import db
from src.ml.data_generator import generate_dataset
from src.ui.extra_pages import Login, forecast_page, live_page, team_page
from src.ml.engine import SAMPLE, find_anomalies, predict_risk

STYLE = """
QWidget { font-family: 'Segoe UI'; font-size: 14px; color: #E6F1FF; }
QMainWindow, QStackedWidget, QMessageBox { background: #0B1426; }
QFrame#sidebar { background: #070E1C; border-right: 1px solid #1C2B4A; }
QLabel { background: transparent; }
QLabel#logo { font-size: 21px; font-weight: bold; padding: 14px 6px; }
QLabel#title { font-size: 28px; font-weight: bold; }
QLabel#muted { color: #8EA3C7; }
QLabel#value { font-size: 34px; font-weight: bold; color: #38E1C6; }
QFrame#card { background: #121F38; border: 1px solid #213357; border-radius: 14px; }
QFrame#drop { background: #0F1D35; border: 2px dashed #38E1C6; border-radius: 16px; }
QPushButton#menu { background: transparent; border: none; border-radius: 8px;
    text-align: left; padding: 12px 14px; color: #A9BCDD; }
QPushButton#menu:hover { background: #121F38; color: white; }
QPushButton#menu:checked { background: #173255; color: #38E1C6; font-weight: bold; }
QPushButton#action { background: #38E1C6; color: #06121F; border: none;
    border-radius: 9px; padding: 12px 20px; font-weight: bold; }
QPushButton#action:hover { background: #6FF0DA; }
QLineEdit, QDoubleSpinBox { background: #0B1426; border: 1px solid #2A3F69;
    border-radius: 8px; padding: 8px; min-height: 22px; }
QLineEdit:focus, QDoubleSpinBox:focus { border: 1px solid #38E1C6; }
QTableWidget { background: #121F38; alternate-background-color: #0F1B32;
    border: 1px solid #213357; border-radius: 10px; gridline-color: #213357; }
QComboBox { background: #0B1426; border: 1px solid #2A3F69; border-radius: 8px; padding: 8px; }
QComboBox QAbstractItemView { background: #121F38; selection-background-color: #173255; }
QHeaderView::section { background: #173255; border: none; padding: 9px; font-weight: bold; }
"""


def label(text, name=""):
    widget = QLabel(text)
    widget.setObjectName(name)
    widget.setWordWrap(True)
    return widget


def action(text, slot):
    button = QPushButton(text)
    button.setObjectName("action")
    button.setCursor(Qt.CursorShape.PointingHandCursor)
    button.clicked.connect(slot)
    return button


def make_table():
    table = QTableWidget()
    table.setAlternatingRowColors(True)
    table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
    table.verticalHeader().setVisible(False)
    table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
    return table


def fill_table(table, data):
    table.clear()
    table.setRowCount(len(data))
    table.setColumnCount(len(data.columns))
    table.setHorizontalHeaderLabels([str(c) for c in data.columns])
    mode = (QHeaderView.ResizeMode.ResizeToContents if len(data.columns) > 5
            else QHeaderView.ResizeMode.Stretch)
    table.horizontalHeader().setSectionResizeMode(mode)
    for r in range(len(data)):
        for c in range(len(data.columns)):
            value = data.iat[r, c]
            table.setItem(r, c, QTableWidgetItem("" if pd.isna(value) else str(value)))


class TelecomVisionWindow(QMainWindow):

    def __init__(self, company, user, role):
        super().__init__()
        self.company, self.user, self.role = company, user, role
        self.setWindowTitle("TelecomVision AI")
        self.resize(1250, 780)
        self.setAcceptDrops(True)
        self.records = db.load_records(company)
        self.results = {}

        central = QWidget()
        root = QHBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(245)
        side = QVBoxLayout(sidebar)
        side.addWidget(label("📡 TelecomVision AI", "logo"))
        side.addWidget(action("＋  Import CSV / Excel", self.import_file))
        side.addSpacing(16)

        self.pages = QStackedWidget()
        self.menu = QButtonGroup(self)
        builders = [
            ("▦  Dashboard", self.dashboard_page),
            ("⇧  Import data", self.import_page),
            ("✎  Manual KPI entry", self.manual_page),
            ("◈  Failure prediction", lambda: self.analysis_page("risk", "Failure prediction", "Run prediction")),
            ("⌁  Anomaly detection", lambda: self.analysis_page("anomaly", "Anomaly detection", "Detect anomalies")),
            ("◉  Live monitoring", lambda: live_page(self)),
            ("↗  Forecast and coverage", lambda: forecast_page(self)),
            ("☺  Team and audit", lambda: team_page(self)),
            ("▤  Reports", self.reports_page),
            ("⚙  Settings", self.settings_page),
        ]
        for index, (name, build) in enumerate(builders):
            button = QPushButton(name)
            button.setObjectName("menu")
            button.setCheckable(True)
            self.menu.addButton(button, index)
            side.addWidget(button)
            self.pages.addWidget(build())
        self.menu.idClicked.connect(self.pages.setCurrentIndex)
        self.menu.button(0).setChecked(True)
        side.addStretch()
        side.addWidget(label("Student Edition, v1.1", "muted"))

        root.addWidget(sidebar)
        root.addWidget(self.pages)
        self.setCentralWidget(central)
        if self.records:
            self.update_dashboard()

    def new_page(self, title, description):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 26, 30, 26)
        layout.setSpacing(14)
        layout.addWidget(label(title, "title"))
        layout.addWidget(label(description, "muted"))
        return page, layout

    def dashboard_page(self):
        page, layout = self.new_page("Network dashboard", "Your KPI data at a glance.")
        cards = QHBoxLayout()
        values = []
        for title, start in [("Total records", "0"), ("Sites", "0"), ("Average latency (ms)", "—"), ("High-risk sites", "—"), ("Anomalies", "—")]:
            card = QFrame()
            card.setObjectName("card")
            box = QVBoxLayout(card)
            box.setContentsMargins(20, 16, 20, 16)
            box.addWidget(label(title, "muted"))
            values.append(label(start, "value"))
            box.addWidget(values[-1])
            cards.addWidget(card)
        self.total_label, self.sites_label, self.latency_label, self.risk_label, self.anomaly_label = values
        layout.addLayout(cards)
        layout.addWidget(action("Import CSV / Excel", self.import_file),
                         alignment=Qt.AlignmentFlag.AlignLeft)
        layout.addWidget(label("Latest 10 records", "muted"))
        self.dashboard_table = make_table()
        layout.addWidget(self.dashboard_table)
        return page

    def import_page(self):
        page, layout = self.new_page("Import network data", "CSV and Excel files are supported.")
        drop = QFrame()
        drop.setObjectName("drop")
        box = QVBoxLayout(drop)
        box.setContentsMargins(24, 28, 24, 28)
        box.setSpacing(12)
        center = Qt.AlignmentFlag.AlignCenter
        hint = label("Drag and drop a file here, or choose one")
        hint.setWordWrap(False)
        box.addWidget(hint, alignment=center)
        box.addWidget(action("Choose file", self.import_file), alignment=center)
        layout.addWidget(drop)
        self.file_status = label("No file imported yet.", "muted")
        layout.addWidget(self.file_status)
        layout.addWidget(action("Load sample data", self.load_sample),
                         alignment=Qt.AlignmentFlag.AlignLeft)
        self.import_table = make_table()
        layout.addWidget(self.import_table)
        return page

    def manual_page(self):
        page, layout = self.new_page("Manual KPI entry", "Add one measurement for a site.")
        card = QFrame()
        card.setObjectName("card")
        grid = QGridLayout(card)
        grid.setContentsMargins(22, 20, 22, 20)
        grid.setSpacing(10)
        self.site_input = QLineEdit()
        self.site_input.setPlaceholderText("Example: SITE_001")
        grid.addWidget(label("Site ID"), 0, 0)
        grid.addWidget(self.site_input, 1, 0, 1, 2)
        fields = [
            ("latency_ms", "Latency (ms)", 0, 100000),
            ("packet_loss_percent", "Packet loss (%)", 0, 100),
            ("jitter_ms", "Jitter (ms)", 0, 100000),
            ("throughput_mbps", "Throughput (Mbps)", 0, 1000000),
            ("bandwidth_utilization_percent", "Bandwidth utilization (%)", 0, 100),
            ("signal_quality_db", "Signal quality (dB)", -200, 100),
        ]
        self.kpi_inputs = {}
        for i, (key, text, low, high) in enumerate(fields):
            spin = QDoubleSpinBox()
            spin.setRange(low, high)
            spin.setValue(0)
            spin.setButtonSymbols(QDoubleSpinBox.ButtonSymbols.NoButtons)
            row, col = 2 + (i // 2) * 2, i % 2
            grid.addWidget(label(text), row, col)
            grid.addWidget(spin, row + 1, col)
            self.kpi_inputs[key] = spin
        layout.addWidget(card)
        layout.addWidget(action("Save record", self.save_manual_data),
                         alignment=Qt.AlignmentFlag.AlignLeft)
        layout.addStretch()
        return page

    def analysis_page(self, kind, title, button):
        note = ("Model is trained on simulated data, so treat scores as a demonstration."
                if kind == "risk" else "Finds records that differ from the rest of your data.")
        page, layout = self.new_page(title, note)
        summary = label("Import data, then run the analysis.", "muted")
        table = make_table()
        layout.addWidget(action(button, lambda: self.run_analysis(kind, summary, table)),
                         alignment=Qt.AlignmentFlag.AlignLeft)
        layout.addWidget(summary)
        layout.addWidget(table)
        self.views = getattr(self, "views", {})
        self.views[kind] = (summary, table)
        return page

    def run_analysis(self, kind, summary, table):
        if not self.records:
            QMessageBox.warning(self, "No data", "Import or enter data first.")
            return
        try:
            data = pd.DataFrame(self.records)
            if kind == "risk":
                result = predict_risk(data, self.threshold.value() / 100)
                flagged = result[result["risk_level"] == "High"]
                sites = flagged["site_id"].nunique() if "site_id" in flagged else len(flagged)
                self.risk_label.setText(str(sites))
                text = f"{len(flagged)} high-risk records out of {len(result)}."
            else:
                result = find_anomalies(data, self.share.value() / 100)
                count = int((result["anomaly_status"] == "Anomaly").sum())
                self.anomaly_label.setText(str(count))
                text = f"{count} anomalies out of {len(result)} records."
            self.results[kind] = result
            fill_table(table, result.head(200))
            summary.setText(text + " Showing up to 200, most severe first.")
        except Exception as error:
            QMessageBox.critical(self, "Analysis error", str(error))

    def settings_page(self):
        page, layout = self.new_page("Settings", "Applied the next time you run an analysis.")
        self.threshold, self.share = QDoubleSpinBox(), QDoubleSpinBox()
        for text, spin, low, high, value in [
                ("High-risk threshold (%)", self.threshold, 1, 99, 50),
                ("Expected share of anomalies (%)", self.share, 1, 30, 5)]:
            spin.setRange(low, high)
            spin.setValue(value)
            spin.setButtonSymbols(QDoubleSpinBox.ButtonSymbols.NoButtons)
            layout.addWidget(label(text))
            layout.addWidget(spin)
        layout.addStretch()
        return page

    def load_sample(self):
        if not SAMPLE.exists():
            generate_dataset(SAMPLE)
        self.load_file(str(SAMPLE))

    def reports_page(self):
        page, layout = self.new_page("Reports", "Export your records, or the last analysis results.")
        layout.addWidget(action("Export records to CSV", self.export_records),
                         alignment=Qt.AlignmentFlag.AlignLeft)
        for kind, text in [("risk", "Export risk results"), ("anomaly", "Export anomaly results")]:
            layout.addWidget(action(text, lambda checked=False, k=kind: self.export_result(k)),
                             alignment=Qt.AlignmentFlag.AlignLeft)
        layout.addStretch()
        return page

    def export_result(self, kind):
        if kind not in self.results:
            QMessageBox.warning(self, "No results", "Run that analysis first.")
            return
        path, _ = QFileDialog.getSaveFileName(
            self, "Save results", f"{kind}_results.csv", "CSV files (*.csv)")
        if path:
            try:
                self.results[kind].to_csv(path, index=False)
            except Exception as error:
                QMessageBox.critical(self, "Export error", str(error))

    def import_file(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Select network data", "", "Data files (*.csv *.xlsx *.xls)")
        if path:
            self.load_file(path)

    def dragEnterEvent(self, event):
        urls = event.mimeData().urls()
        if urls and urls[0].toLocalFile().lower().endswith((".csv", ".xlsx", ".xls")):
            event.acceptProposedAction()

    def dropEvent(self, event):
        self.load_file(event.mimeData().urls()[0].toLocalFile())

    def load_file(self, path):
        try:
            read = pd.read_csv if path.lower().endswith(".csv") else pd.read_excel
            data = read(path)
            if data.empty:
                QMessageBox.warning(self, "Empty file", "The file has no records.")
                return
            if not self.add_records(data):
                return
            fill_table(self.import_table, data)
            self.file_status.setText(f"Imported {len(data)} records from {path}")
            self.menu.button(1).click()
        except Exception as error:
            QMessageBox.critical(self, "Import error", str(error))

    def add_records(self, data):
        if self.role == "viewer":
            QMessageBox.warning(self, "Read only", "Viewers cannot add data.")
            return False
        rows = json.loads(data.to_json(orient="records", date_format="iso"))
        db.save_records(self.company, rows)
        db.log(self.company, self.user, f"added {len(rows)} records")
        self.records = (self.records + rows)[-5000:]
        self.update_dashboard()
        return True

    def save_manual_data(self):
        site = self.site_input.text().strip()
        if not site:
            QMessageBox.warning(self, "Missing site ID", "Please enter a site ID.")
            return
        record = {"timestamp": datetime.now().isoformat(timespec="seconds"), "site_id": site}
        record.update({key: w.value() for key, w in self.kpi_inputs.items()})
        if not self.add_records(pd.DataFrame([record])):
            return
        self.site_input.clear()
        for widget in self.kpi_inputs.values():
            widget.setValue(0)
        QMessageBox.information(self, "Saved", "Record saved.")

    def update_dashboard(self):
        self.results.clear()
        self.risk_label.setText("—")
        self.anomaly_label.setText("—")
        for summary, table in self.views.values():
            table.setRowCount(0)
            summary.setText("Data changed. Run the analysis again.")
        data = pd.DataFrame(self.records)
        self.total_label.setText(str(len(data)))
        if "site_id" in data:
            self.sites_label.setText(str(data["site_id"].nunique()))
        if "latency_ms" in data:
            latency = pd.to_numeric(data["latency_ms"], errors="coerce").mean()
            self.latency_label.setText("—" if pd.isna(latency) else f"{latency:.1f}")
        fill_table(self.dashboard_table, data.tail(10))

    def export_records(self):
        if not self.records:
            QMessageBox.warning(self, "No data", "There are no records to export.")
            return
        path, _ = QFileDialog.getSaveFileName(
            self, "Save report", "network_report.csv", "CSV files (*.csv)")
        if path:
            try:
                pd.DataFrame(self.records).to_csv(path, index=False)
                QMessageBox.information(self, "Exported", "Report saved.")
            except Exception as error:
                QMessageBox.critical(self, "Export error", str(error))


def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setStyleSheet(STYLE)
    app.setWindowIcon(QIcon(os.path.join(getattr(sys, "_MEIPASS", "."), "logo.ico")))
    dialog = Login()
    if not dialog.exec():
        return
    window = TelecomVisionWindow(*dialog.session)
    window.show()
    sys.exit(app.exec())
