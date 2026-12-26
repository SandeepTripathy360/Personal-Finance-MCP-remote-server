"""Shared MCP server instance and project paths."""

import os
from pathlib import Path

from fastmcp import FastMCP
from fastmcp.server.auth import StaticTokenVerifier

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DB_PATH = Path(
    os.environ.get("EXPENSE_TRACKER_DB_PATH", str(PROJECT_ROOT / "expenses.db"))
).expanduser()
CATEGORIES_PATH = Path(__file__).resolve().parent / "resources" / "categories.json"

AUTH_TOKEN = os.environ.get("MCP_AUTH_TOKEN")
auth = (
    StaticTokenVerifier(
        tokens={AUTH_TOKEN: {"client_id": "personal-finance-client"}},
    )
    if AUTH_TOKEN
    else None
)

mcp = FastMCP("PersonalFinance", auth=auth)
