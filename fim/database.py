import sqlite3
from contextlib import closing
from datetime import datetime

from config import DB_FILE

SCHEMA = """
CREATE TABLE IF NOT EXISTS scans (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    root TEXT, scanned_at TEXT, source TEXT,
    total_files INTEGER, changes_count INTEGER
);
CREATE TABLE IF NOT EXISTS alerts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    scan_id INTEGER,            -- NULL for real-time alerts
    path TEXT, change TEXT, severity TEXT,
    old_hash TEXT, new_hash TEXT, detected_at TEXT,
    FOREIGN KEY (scan_id) REFERENCES scans(id)
);
"""


def connect():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with closing(connect()) as conn:
        conn.executescript(SCHEMA)
        conn.commit()


def save_scan(result, source="manual"):
    with closing(connect()) as conn:
        cur = conn.execute(
            "INSERT INTO scans (root, scanned_at, source, total_files, changes_count) "
            "VALUES (?, ?, ?, ?, ?)",
            (result["root"], result["scanned_at"], source,
             result["total_files"], len(result["changes"])))
        scan_id = cur.lastrowid
        conn.executemany(
            "INSERT INTO alerts (scan_id, path, change, severity, old_hash, new_hash, detected_at) "
            "VALUES (?, ?, ?, ?, ?, ?, ?)",
            [(scan_id, c["path"], c["change"], c["severity"], c["old_hash"],
              c["new_hash"], result["scanned_at"]) for c in result["changes"]])
        conn.commit()
    return scan_id


def save_alert(path, change, severity, old_hash=None, new_hash=None):
    """Store one real-time alert (not tied to a scan)."""
    with closing(connect()) as conn:
        conn.execute(
            "INSERT INTO alerts (scan_id, path, change, severity, old_hash, new_hash, detected_at) "
            "VALUES (NULL, ?, ?, ?, ?, ?, ?)",
            (path, change, severity, old_hash, new_hash,
             datetime.now().isoformat(timespec="seconds")))
        conn.commit()


def get_scans(limit=20):
    with closing(connect()) as conn:
        return conn.execute("SELECT * FROM scans ORDER BY id DESC LIMIT ?", (limit,)).fetchall()


def get_scan(scan_id):
    with closing(connect()) as conn:
        scan = conn.execute("SELECT * FROM scans WHERE id = ?", (scan_id,)).fetchone()
        alerts = conn.execute("SELECT * FROM alerts WHERE scan_id = ? ORDER BY id", (scan_id,)).fetchall()
        return scan, alerts


def get_alerts(severity=None, limit=500):
    sql, args = "SELECT * FROM alerts", []
    if severity:
        sql += " WHERE severity = ?"
        args.append(severity)
    sql += " ORDER BY id DESC LIMIT ?"
    args.append(limit)
    with closing(connect()) as conn:
        return conn.execute(sql, args).fetchall()


def severity_counts():
    with closing(connect()) as conn:
        rows = conn.execute("SELECT severity, COUNT(*) AS n FROM alerts GROUP BY severity").fetchall()
    counts = {"High": 0, "Medium": 0, "Low": 0}
    counts.update({r["severity"]: r["n"] for r in rows})
    return counts
