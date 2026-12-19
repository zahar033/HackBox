import os
import sqlite3
from contextlib import closing

SCHEMA = """
CREATE TABLE IF NOT EXISTS scans (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    tool TEXT NOT NULL,
    target TEXT NOT NULL,
    command TEXT NOT NULL,
    profile TEXT,
    started_at TEXT NOT NULL,
    finished_at TEXT,
    status TEXT NOT NULL DEFAULT 'running'
);

CREATE TABLE IF NOT EXISTS findings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    scan_id INTEGER NOT NULL,
    template_id TEXT,
    name TEXT,
    severity TEXT,
    matched_at TEXT,
    description TEXT,
    raw TEXT,
    FOREIGN KEY (scan_id) REFERENCES scans (id)
);

CREATE INDEX IF NOT EXISTS idx_findings_scan_id ON findings (scan_id);
"""


class Database:
    def __init__(self, db_path: str):
        self.db_path = db_path
        directory = os.path.dirname(db_path)
        if directory:
            os.makedirs(directory, exist_ok=True)
        self._init_schema()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_schema(self) -> None:
        with closing(self._connect()) as conn, conn:
            conn.executescript(SCHEMA)

    def create_scan(self, tool: str, target: str, command: str,
                     profile: str, started_at: str) -> int:
        with closing(self._connect()) as conn, conn:
            cur = conn.execute(
                "INSERT INTO scans (tool, target, command, profile, started_at, status) "
                "VALUES (?, ?, ?, ?, ?, 'running')",
                (tool, target, command, profile, started_at),
            )
            return cur.lastrowid

    def finish_scan(self, scan_id: int, finished_at: str, status: str = "finished") -> None:
        with closing(self._connect()) as conn, conn:
            conn.execute(
                "UPDATE scans SET finished_at = ?, status = ? WHERE id = ?",
                (finished_at, status, scan_id),
            )

    def get_recent_scans(self, limit: int = 20) -> list:
        with closing(self._connect()) as conn:
            rows = conn.execute(
                "SELECT * FROM scans ORDER BY id DESC LIMIT ?", (limit,)
            ).fetchall()
            return [dict(r) for r in rows]

    def get_scan(self, scan_id: int) -> dict | None:
        with closing(self._connect()) as conn:
            row = conn.execute(
                "SELECT * FROM scans WHERE id = ?", (scan_id,)
            ).fetchone()
            return dict(row) if row else None

    def add_finding(self, scan_id: int, finding: dict) -> None:
        with closing(self._connect()) as conn, conn:
            conn.execute(
                "INSERT INTO findings "
                "(scan_id, template_id, name, severity, matched_at, description, raw) "
                "VALUES (?, ?, ?, ?, ?, ?, ?)",
                (
                    scan_id,
                    finding.get("template_id"),
                    finding.get("name"),
                    finding.get("severity"),
                    finding.get("matched_at"),
                    finding.get("description"),
                    finding.get("raw"),
                ),
            )

    def get_findings(self, scan_id: int) -> list:
        with closing(self._connect()) as conn:
            rows = conn.execute(
                "SELECT * FROM findings WHERE scan_id = ? ORDER BY id", (scan_id,)
            ).fetchall()
            return [dict(r) for r in rows]

    def count_findings_by_severity(self, scan_id: int) -> dict:
        with closing(self._connect()) as conn:
            rows = conn.execute(
                "SELECT severity, COUNT(*) AS cnt FROM findings "
                "WHERE scan_id = ? GROUP BY severity",
                (scan_id,),
            ).fetchall()
            return {row["severity"]: row["cnt"] for row in rows}
