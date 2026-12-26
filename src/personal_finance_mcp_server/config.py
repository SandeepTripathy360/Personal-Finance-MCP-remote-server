"""Runtime configuration shared across the application."""

import os
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DB_PATH = Path(
    os.environ.get("EXPENSE_TRACKER_DB_PATH", str(PROJECT_ROOT / "expenses.db"))
).expanduser()
CATEGORIES_PATH = Path(__file__).resolve().parent / "resources" / "categories.json"
AUTH_TOKEN = os.environ.get("MCP_AUTH_TOKEN")
