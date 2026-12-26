"""Application entry point and shared FastMCP instance."""

import asyncio
import os

from .config import AUTH_TOKEN, CATEGORIES_PATH
from .server import mcp
from .tools import anomalies as _anomalies
from .tools import analytics as _analytics
from .tools import budgets as _budgets
from .tools import categorization as _categorization
from .tools import duplicates as _duplicates
from .tools import expenses as _expenses
from .tools import insights as _insights


@mcp.resource("expense://categories", mime_type="application/json")
async def categories() -> str:
    """Return the current category definitions."""
    return await asyncio.to_thread(CATEGORIES_PATH.read_text, encoding="utf-8")


async def async_main() -> None:
    """Initialize storage and run the authenticated HTTP MCP server."""
    if not AUTH_TOKEN:
        raise SystemExit("MCP_AUTH_TOKEN must be set before starting the server")

    await mcp.run_async(
        transport="http",
        host=os.environ.get("MCP_HOST", "0.0.0.0"),
        port=int(os.environ.get("MCP_PORT", "8000")),
    )


def main() -> None:
    """Console-script entry point for the async HTTP server."""
    asyncio.run(async_main())


if __name__ == "__main__":
    main()
