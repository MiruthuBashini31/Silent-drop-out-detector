"""Alert storage (SQLite), real-time WebSocket broadcast and optional email."""
import smtplib
import sqlite3
from datetime import datetime
from email.message import EmailMessage
from typing import List

from fastapi import WebSocket
from app import config


def _conn():
    conn = sqlite3.connect(config.DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("""CREATE TABLE IF NOT EXISTS alerts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_id TEXT, name TEXT, probability REAL, risk_level TEXT,
        reasons TEXT, created_at TEXT, resolved INTEGER DEFAULT 0)""")
    return conn


def save_alert(student_id, name, probability, level, reasons) -> dict:
    created = datetime.utcnow().isoformat(timespec="seconds")
    with _conn() as c:
        cur = c.execute(
            "INSERT INTO alerts(student_id,name,probability,risk_level,reasons,created_at) VALUES (?,?,?,?,?,?)",
            (student_id, name, probability, level, "; ".join(reasons), created),
        )
        alert_id = cur.lastrowid
    return {"id": alert_id, "student_id": student_id, "name": name, "probability": probability,
            "risk_level": level, "reasons": reasons, "created_at": created}


def list_alerts(only_open: bool = True) -> List[dict]:
    q = "SELECT * FROM alerts" + (" WHERE resolved=0" if only_open else "") + " ORDER BY id DESC LIMIT 200"
    with _conn() as c:
        return [dict(r) for r in c.execute(q).fetchall()]


def resolve_alert(alert_id: int) -> bool:
    with _conn() as c:
        return c.execute("UPDATE alerts SET resolved=1 WHERE id=?", (alert_id,)).rowcount > 0


def send_email(alert: dict) -> None:
    if not (config.SMTP_HOST and config.ALERT_TO_EMAIL):
        return
    msg = EmailMessage()
    msg["Subject"] = f"[Early Warning] {alert['name']} flagged {alert['risk_level']} risk"
    msg["From"] = config.SMTP_USER
    msg["To"] = config.ALERT_TO_EMAIL
    msg.set_content(
        f"Student: {alert['name']} ({alert['student_id']})\n"
        f"Dropout probability: {alert['probability']:.0%}\nReasons: {', '.join(alert['reasons'])}"
    )
    with smtplib.SMTP(config.SMTP_HOST, config.SMTP_PORT) as s:
        s.starttls()
        s.login(config.SMTP_USER, config.SMTP_PASSWORD)
        s.send_message(msg)


class ConnectionManager:
    def __init__(self):
        self.active: List[WebSocket] = []

    async def connect(self, ws: WebSocket):
        await ws.accept()
        self.active.append(ws)

    def disconnect(self, ws: WebSocket):
        if ws in self.active:
            self.active.remove(ws)

    async def broadcast(self, payload: dict):
        for ws in list(self.active):
            try:
                await ws.send_json(payload)
            except Exception:
                self.disconnect(ws)


manager = ConnectionManager()
