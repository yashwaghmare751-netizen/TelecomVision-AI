from concurrent.futures import ThreadPoolExecutor

import pandas as pd
from PySide6.QtCore import Qt, QTimer, QPointF
from PySide6.QtGui import QColor, QPainter, QPen, QPolygonF
from PySide6.QtWidgets import (QComboBox, QDialog, QHBoxLayout, QLineEdit, QMessageBox,
                               QSpinBox, QVBoxLayout, QWidget)

from src.core import db
from src.core.connectors import alerts, fetch_api, simulate
from src.ml.forecast import coverage, forecast


def field(hint, secret=False):
    box = QLineEdit()
    box.setPlaceholderText(hint)
    if secret:
        box.setEchoMode(QLineEdit.EchoMode.Password)
    return box


class Login(QDialog):
    def __init__(self):
        from src.ui.main_window import action, label
        super().__init__()
        self.setWindowTitle("TelecomVision AI sign in")
        self.setMinimumWidth(380)
        layout = QVBoxLayout(self)
        layout.addWidget(label("Company sign in", "title"))
        self.inputs = [field("Company name"), field("Username"), field("Password (8+ characters)", True)]
        for box in self.inputs:
            layout.addWidget(box)
        layout.addWidget(action("Sign in", lambda: self.submit(False)))
        layout.addWidget(action("Register new company", lambda: self.submit(True)))

    def submit(self, new):
        company, name, password = [b.text() for b in self.inputs]
        company, name = company.strip().lower(), name.strip()
        try:
            if new:
                db.register_company(company, name, password)
            self.session = (company, name, db.login(company, name, password))
            self.accept()
        except ValueError as error:
            QMessageBox.warning(self, "Sign in", str(error))


class Chart(QWidget):
    def __init__(self):
        super().__init__()
        self.values = []
        self.title = "Average latency (ms)"
        self.setMinimumHeight(150)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.fillRect(self.rect(), QColor("#121F38"))
        p.setPen(QColor("#8EA3C7"))
        top = max(self.values, default=1) * 1.2 or 1
        p.drawText(12, 20, f"{self.title}, scale 0 to {top:.0f}")
        step = (self.width() - 24) / max(len(self.values) - 1, 1)
        height = self.height() - 40
        p.setPen(QPen(QColor("#38E1C6"), 2))
        p.drawPolyline(QPolygonF([QPointF(12 + i * step, self.height() - 10 - v / top * height)
                                  for i, v in enumerate(self.values)]))


def live_page(window):
    from src.ui.main_window import action, fill_table, make_table
    page, layout = window.new_page("Live monitoring", "Poll a simulator or a company REST API (read only).")
    source = QComboBox()
    source.addItems(["Demo simulator", "REST API (cloud or local server)"])
    url, token = field("https://your-server/api/kpis"), field("API token (not saved)", True)
    seconds = QSpinBox()
    seconds.setRange(2, 3600)
    seconds.setValue(5)
    seconds.setSuffix(" s")
    row = QHBoxLayout()
    for widget in (source, url, token, seconds):
        row.addWidget(widget)
    layout.addLayout(row)
    status, chart, table = QLineEdit("Stopped"), Chart(), make_table()
    status.setReadOnly(True)
    pool, state = ThreadPoolExecutor(max_workers=1), {"job": None, "wait": 0}
    timer = QTimer(window)

    def stop(text="Stopped"):
        timer.stop()
        state["job"] = None
        status.setText(text)

    def start():
        if window.role == "viewer":
            return stop("Viewers cannot collect data.")
        state.update(job=None, wait=0)
        status.setText("Connecting...")
        db.log(window.company, window.user, f"started {source.currentText()}")
        timer.start(1000)

    def tick():
        job = state["job"]
        if job is None:
            state["wait"] -= 1
            if state["wait"] <= 0:
                if source.currentIndex() == 0:
                    state["job"] = pool.submit(simulate)
                else:
                    state["job"] = pool.submit(fetch_api, url.text().strip(), token.text())
        elif job.done():
            state.update(job=None, wait=seconds.value())
            try:
                data = job.result()
                window.add_records(data)
                latency = pd.to_numeric(data.get("latency_ms"), errors="coerce")
                chart.values = (chart.values + [float(pd.Series(latency).mean())])[-60:]
                chart.update()
                found = alerts(data)
                fill_table(table, found)
                status.setText(f"Received {len(data)} records, {len(found)} alerts in latest batch")
            except Exception as error:
                stop(f"Stopped: {error}")

    timer.timeout.connect(tick)
    buttons = QHBoxLayout()
    buttons.addWidget(action("Start", start))
    buttons.addWidget(action("Stop", lambda: stop()))
    buttons.addStretch()
    layout.addLayout(buttons)
    for widget in (status, chart, table):
        layout.addWidget(widget)
    return page


def team_page(window):
    from src.ui.main_window import action, fill_table, make_table
    page, layout = window.new_page("Team and audit", f"{window.company}: signed in as {window.user} ({window.role}).")
    table = make_table()

    def refresh():
        fill_table(table, pd.DataFrame(db.audit_log(window.company), columns=["time", "user", "action"]))

    if window.role == "admin":
        name, password, role = field("New username"), field("Password (8+)", True), QComboBox()
        role.addItems(["engineer", "viewer"])

        def add():
            try:
                db.add_user(window.company, name.text().strip(), password.text(), role.currentText())
                db.log(window.company, window.user, f"added user {name.text().strip()}")
                name.clear()
                password.clear()
                refresh()
            except ValueError as error:
                QMessageBox.warning(window, "Add user", str(error))

        for widget in (name, password, role):
            layout.addWidget(widget)
        layout.addWidget(action("Add user", add), alignment=Qt.AlignmentFlag.AlignLeft)
        layout.addWidget(action("Refresh log", refresh), alignment=Qt.AlignmentFlag.AlignLeft)
        refresh()
        layout.addWidget(table)
        window.pages.currentChanged.connect(
            lambda i: window.pages.widget(i) is page and refresh())
    layout.addStretch()
    return page


def forecast_page(window):
    from src.ui.main_window import action, fill_table, label, make_table
    page, layout = window.new_page("Forecast and coverage",
                                   "Next 12 intervals, plus signal rating by fixed dB bands.")
    column = QComboBox()
    column.addItems(["latency_ms", "throughput_mbps"])
    info, chart, table = label("", "muted"), Chart(), make_table()

    def run():
        try:
            data = pd.DataFrame(window.records)
            history, future, error = forecast(data, column.currentText())
            chart.title = f"{column.currentText()}: recent values, then forecast"
            chart.values = history + future
            chart.update()
            counts = coverage(data)
            fill_table(table, pd.DataFrame({"coverage": counts.index.astype(str), "records": counts.values}))
            info.setText(f"Next value: {future[0]:.1f}. Average test error: {error:.1f}. "
                         f"The last {len(future)} points are the forecast.")
        except Exception as problem:
            QMessageBox.warning(window, "Forecast", str(problem))

    layout.addWidget(column)
    layout.addWidget(action("Run forecast", run), alignment=Qt.AlignmentFlag.AlignLeft)
    for widget in (info, chart, table):
        layout.addWidget(widget)
    return page
