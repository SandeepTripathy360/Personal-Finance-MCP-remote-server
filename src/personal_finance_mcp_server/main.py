"""Application entry point and shared FastMCP instance."""

import os
import sqlite3

from .server import AUTH_TOKEN, CATEGORIES_PATH, DB_PATH, mcp
from .tools import anomalies as _anomalies
from .tools import analytics as _analytics
from .tools import budgets as _budgets
from .tools import categorization as _categorization
from .tools import duplicates as _duplicates
from .tools import expenses as _expenses
from .tools import insights as _insights


@mcp.resource("expense://categories", mime_type="application/json")
def categories() -> str:
    """Return the current category definitions."""
    return CATEGORIES_PATH.read_text(encoding="utf-8")


def init_db() -> None:
    """Create the database tables used by the tools."""
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB_PATH) as connection:
        connection.execute(
            """CREATE TABLE IF NOT EXISTS expenses(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT NOT NULL,
                amount REAL NOT NULL,
                category TEXT NOT NULL,
                subcategory TEXT DEFAULT '',
                note TEXT DEFAULT ''
            )"""
        )
        connection.execute(
            """CREATE TABLE IF NOT EXISTS budgets(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                month TEXT NOT NULL,
                category TEXT NOT NULL,
                subcategory TEXT NOT NULL DEFAULT '',
                budget_amount REAL NOT NULL,
                UNIQUE(month, category, subcategory)
            )"""
        )


# Hosted FastMCP platforms load the `mcp` object from this module and do not
# execute the `__main__` block. Initialize the schema during import so tools
# have their tables even when the platform starts the server directly.
init_db()


def main() -> None:
    """Initialize storage and run the authenticated HTTP MCP server."""
    if not AUTH_TOKEN:
        raise SystemExit("MCP_AUTH_TOKEN must be set before starting the server")

    init_db()
    mcp.run(
        transport="http",
        host=os.environ.get("MCP_HOST", "0.0.0.0"),
        port=int(os.environ.get("MCP_PORT", "8000")),
    )


if __name__ == "__main__":
    main()
