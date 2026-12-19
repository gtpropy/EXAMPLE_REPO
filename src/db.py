"""SQLite storage for sensor readings."""

import json
import sqlite3
from contextlib import closing
from datetime import datetime, timezone

_SCHEMA = """
CREATE TABLE IF NOT EXISTS readings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    recorded_at TEXT NOT NULL,
    device_id TEXT NOT NULL,
    source TEXT NOT NULL,
    ph REAL NOT NULL,
    turbidity REAL NOT NULL,
    temperature REAL NOT NULL,
    level TEXT NOT NULL,
    reasons TEXT NOT NULL
)
"""


def _connect(path):
    connection = sqlite3.connect(path)
    connection.row_factory = sqlite3.Row
    return connection


def init_db(path):
    """Create the readings table if it does not exist yet."""
    with closing(_connect(path)) as connection, connection:
        connection.execute(_SCHEMA)


def insert_reading(path, reading):
    """Store one reading and return it with its id and timestamp."""
    row = dict(reading, recorded_at=datetime.now(timezone.utc).isoformat(timespec="seconds"))
    with closing(_connect(path)) as connection, connection:
        cursor = connection.execute(
            "INSERT INTO readings (recorded_at, device_id, source, ph, turbidity,"
            " temperature, level, reasons) VALUES (:recorded_at, :device_id, :source,"
            " :ph, :turbidity, :temperature, :level, :reasons)",
            dict(row, reasons=json.dumps(row["reasons"])),
        )
    return dict(row, id=cursor.lastrowid)


def recent_readings(path, limit=50):
    """Return up to `limit` newest readings, oldest first (ready for charting)."""
    with closing(_connect(path)) as connection:
        rows = connection.execute(
            "SELECT * FROM readings ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()
    return [dict(row, reasons=json.loads(row["reasons"])) for row in reversed(rows)]
