"""Asynchronous SQLite persistence and reporting queries."""

from __future__ import annotations

from pathlib import Path
import sqlite3
from typing import Any


class Database:
    """Small SQLite repository used by the bot handlers."""

    def __init__(self, path: str | Path = "crm.db") -> None:
        self.path = str(path)
        self.connection: sqlite3.Connection | None = None

    async def connect(self) -> None:
        self.connection = sqlite3.connect(self.path)
        self.connection.row_factory = sqlite3.Row

    def _connection(self) -> sqlite3.Connection:
        if self.connection is None:
            raise RuntimeError("Database is not connected")
        return self.connection

    async def initialize(self) -> None:
        self._connection().executescript(
            """
            CREATE TABLE IF NOT EXISTS customers_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                service TEXT NOT NULL,
                status TEXT NOT NULL,
                amount INTEGER NOT NULL CHECK (amount >= 0)
            );
            CREATE INDEX IF NOT EXISTS idx_customers_log_date
                ON customers_log(date);
            CREATE INDEX IF NOT EXISTS idx_customers_log_service
                ON customers_log(service);
            """
        )
        self._connection().commit()

    async def close(self) -> None:
        if self.connection is not None:
            self.connection.close()
            self.connection = None

    async def add_customer(self, service: str, status: str, amount: int) -> int:
        cursor = self._connection().execute(
            "INSERT INTO customers_log(service, status, amount) VALUES (?, ?, ?)",
            (service, status, amount),
        )
        self._connection().commit()
        return int(cursor.lastrowid or 0)

    async def _one(self, query: str) -> dict[str, Any]:
        cursor = self._connection().execute(query)
        row = cursor.fetchone()
        return dict(row) if row else {}

    async def today_statistics(self) -> dict[str, int]:
        row = await self._one(
            """
            SELECT COUNT(*) AS visitors,
                   COALESCE(SUM(status != 'Asked price only'), 0) AS orders,
                   COALESCE(SUM(status = 'Asked price only'), 0) AS inquiries,
                   COALESCE(SUM(amount), 0) AS revenue
            FROM customers_log
            WHERE date(date, 'localtime') = date('now', 'localtime')
            """
        )
        return {key: int(value) for key, value in row.items()}

    async def weekly_statistics(self) -> dict[str, Any]:
        row = await self._one(
            """
            SELECT COUNT(*) AS visitors, COALESCE(SUM(amount), 0) AS revenue
            FROM customers_log
            WHERE date(date, 'localtime') >= date('now', 'localtime', '-6 days')
            """
        )
        top = await self._one(
            """
            SELECT service, COUNT(*) AS requests
            FROM customers_log
            WHERE date(date, 'localtime') >= date('now', 'localtime', '-6 days')
            GROUP BY service
            ORDER BY requests DESC, service ASC
            LIMIT 1
            """
        )
        return {
            "visitors": int(row.get("visitors", 0)),
            "revenue": int(row.get("revenue", 0)),
            "top_service": top.get("service", "No data"),
            "top_requests": int(top.get("requests", 0)),
        }

    async def service_report(self) -> list[dict[str, Any]]:
        cursor = self._connection().execute(
            """
            SELECT service, COUNT(*) AS requests,
                   COALESCE(SUM(status != 'Asked price only'), 0) AS orders,
                   COALESCE(SUM(amount), 0) AS revenue
            FROM customers_log
            GROUP BY service
            ORDER BY requests DESC, service ASC
            """
        )
        rows = cursor.fetchall()
        return [dict(row) for row in rows]
