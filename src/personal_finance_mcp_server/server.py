"""Shared MCP server instance and project paths."""

from contextlib import asynccontextmanager
from collections.abc import AsyncIterator

from fastmcp import FastMCP
from fastmcp.server.auth import StaticTokenVerifier

from .config import AUTH_TOKEN
from .database import init_db

auth = (
    StaticTokenVerifier(
        tokens={AUTH_TOKEN: {"client_id": "personal-finance-client"}},
    )
    if AUTH_TOKEN
    else None
)


@asynccontextmanager
async def lifespan(_: FastMCP) -> AsyncIterator[None]:
    """Initialize SQLite asynchronously when the MCP server starts."""
    await init_db()
    yield


mcp = FastMCP("PersonalFinance", auth=auth, lifespan=lifespan)
