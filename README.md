# PrintShop Micro-CRM Telegram Bot

A local-only Telegram bot for recording print-shop customer interactions and viewing practical business statistics. It uses Python 3.11+, aiogram 3, and a local SQLite database (`crm.db`). No web server or external database is required.

## Features

- Inline start menu with customer entry, today's statistics, weekly statistics, and service report.
- Three-step aiogram FSM: service → customer status → amount.
- Seven built-in print-shop and stationery services.
- Numeric validation; zero is accepted, negative and non-numeric input is rejected.
- Automatic SQLite schema creation at startup using Python's standard library.
- Today's visitor/order/inquiry/revenue totals.
- Seven-day visitors, revenue, and most-requested service.
- Per-service request, actual-order, and revenue totals.

## Project tree

```text
.
├── .env.example
├── .gitignore
├── README.md
├── main.py
├── requirements.txt
└── app
    ├── config.py
    ├── db
    │   └── database.py
    ├── handlers
    │   └── bot.py
    ├── keyboards
    │   └── inline.py
    ├── states
    │   └── customer_flow.py
    └── utils
        └── middlewares.py
```

## Run locally

1. Install Python 3.11 or newer and open a terminal in this directory.
2. Create and activate a virtual environment:

   ```bash
   python -m venv .venv
   # Linux/macOS
   source .venv/bin/activate
   # Windows PowerShell instead:
   # .venv\Scripts\Activate.ps1
   ```

3. Install dependencies:

   ```bash
   python -m pip install -r requirements.txt
   ```

4. Create the local environment file:

   ```bash
   cp .env.example .env
   ```

   On Windows, use `copy .env.example .env`. Open `.env` and replace the placeholder with the token obtained from Telegram's **@BotFather**:

   ```env
   BOT_TOKEN=123456789:your_real_token
   ```

5. Start the bot:

   ```bash
   python main.py
   ```

On first launch, `crm.db` and its `customers_log` table are created automatically. Stop the bot with `Ctrl+C`. Keep `.env` private; it is excluded from Git.

## Database schema

```sql
CREATE TABLE customers_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    date DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    service TEXT NOT NULL,
    status TEXT NOT NULL,
    amount INTEGER NOT NULL CHECK (amount >= 0)
);
```

An “actual order” in reports means any status other than **Asked price only**. Weekly statistics include today and the previous six local calendar days.
