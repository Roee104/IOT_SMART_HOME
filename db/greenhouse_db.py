# db/greenhouse_db.py
from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import List, Optional, Tuple


class GreenhouseDB:
    def __init__(self, db_path: str = "greenhouse.db") -> None:
        self.db_path = db_path
        self._ensure_tables()

    def _connect(self) -> sqlite3.Connection:
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(self.db_path, check_same_thread=False)
        conn.execute("PRAGMA journal_mode=WAL;")
        return conn

    def _ensure_tables(self) -> None:
        conn = self._connect()
        try:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS readings (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    ts TEXT NOT NULL,
                    temp REAL NOT NULL,
                    hum REAL NOT NULL
                );
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS targets (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    ts TEXT NOT NULL,
                    target_temp REAL NOT NULL,
                    target_hum REAL NOT NULL
                );
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS device_state (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    ts TEXT NOT NULL,
                    device TEXT NOT NULL,
                    state TEXT NOT NULL
                );
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS alerts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    ts TEXT NOT NULL,
                    level TEXT NOT NULL,
                    message TEXT NOT NULL
                );
                """
            )
            conn.commit()
        finally:
            conn.close()

    # ---------------- insert ----------------

    def insert_reading(self, ts: str, temp: float, hum: float) -> None:
        conn = self._connect()
        try:
            conn.execute(
                "INSERT INTO readings(ts, temp, hum) VALUES (?, ?, ?);",
                (ts, temp, hum),
            )
            conn.commit()
        finally:
            conn.close()

    def insert_targets(self, ts: str, target_temp: float, target_hum: float) -> None:
        conn = self._connect()
        try:
            conn.execute(
                "INSERT INTO targets(ts, target_temp, target_hum) VALUES (?, ?, ?);",
                (ts, target_temp, target_hum),
            )
            conn.commit()
        finally:
            conn.close()

    def insert_device_state(self, ts: str, device: str, state: str) -> None:
        conn = self._connect()
        try:
            conn.execute(
                "INSERT INTO device_state(ts, device, state) VALUES (?, ?, ?);",
                (ts, device, state),
            )
            conn.commit()
        finally:
            conn.close()

    def insert_alert(self, ts: str, level: str, message: str) -> None:
        conn = self._connect()
        try:
            conn.execute(
                "INSERT INTO alerts(ts, level, message) VALUES (?, ?, ?);",
                (ts, level, message),
            )
            conn.commit()
        finally:
            conn.close()

    # ---------------- fetch ----------------

    def fetch_last_reading(self) -> Optional[Tuple[str, float, float]]:
        conn = self._connect()
        try:
            cur = conn.execute(
                "SELECT ts, temp, hum FROM readings ORDER BY id DESC LIMIT 1;"
            )
            row = cur.fetchone()
            return row if row else None
        finally:
            conn.close()

    def fetch_last_targets(self) -> Optional[Tuple[str, float, float]]:
        conn = self._connect()
        try:
            cur = conn.execute(
                "SELECT ts, target_temp, target_hum FROM targets ORDER BY id DESC LIMIT 1;"
            )
            row = cur.fetchone()
            return row if row else None
        finally:
            conn.close()

    def fetch_recent_alerts(self, limit: int = 20) -> List[Tuple[str, str, str]]:
        conn = self._connect()
        try:
            cur = conn.execute(
                "SELECT ts, level, message FROM alerts ORDER BY id DESC LIMIT ?;",
                (limit,),
            )
            return cur.fetchall()
        finally:
            conn.close()

    def fetch_recent_readings(self, limit: int = 50) -> List[Tuple[str, float, float]]:
        conn = self._connect()
        try:
            cur = conn.execute(
                "SELECT ts, temp, hum FROM readings ORDER BY id DESC LIMIT ?;",
                (limit,),
            )
            return cur.fetchall()
        finally:
            conn.close()
