"""Database integration tests using a temporary SQLite file."""

import tempfile
import unittest
from pathlib import Path

from app.db.database import Database


class DatabaseTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.db = Database(Path(self.temp.name) / "test.db")
        await self.db.connect()
        await self.db.initialize()

    async def asyncTearDown(self) -> None:
        await self.db.close()
        self.temp.cleanup()

    async def test_reports_aggregate_customer_logs(self) -> None:
        await self.db.add_customer("Banner", "Placed order", 120)
        await self.db.add_customer("Banner", "Asked price only", 0)
        await self.db.add_customer("Design", "Urgent client", 80)

        today = await self.db.today_statistics()
        self.assertEqual(today, {"visitors": 3, "orders": 2, "inquiries": 1, "revenue": 200})

        weekly = await self.db.weekly_statistics()
        self.assertEqual(weekly["visitors"], 3)
        self.assertEqual(weekly["top_service"], "Banner")

        report = await self.db.service_report()
        self.assertEqual(report[0], {"service": "Banner", "requests": 2, "orders": 1, "revenue": 120})

    async def test_empty_reports_return_zeroes(self) -> None:
        self.assertEqual(
            await self.db.today_statistics(),
            {"visitors": 0, "orders": 0, "inquiries": 0, "revenue": 0},
        )
        self.assertEqual((await self.db.weekly_statistics())["top_service"], "No data")
        self.assertEqual(await self.db.service_report(), [])
