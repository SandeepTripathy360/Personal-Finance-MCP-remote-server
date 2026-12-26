"""Async SQLite connection and schema helpers."""

from contextlib import asynccontextmanager
from typing import AsyncIterator

import aiosqlite

from .config import DB_PATH


@asynccontextmanager
async def database_connection() -> AsyncIterator[aiosqlite.Connection]:
    """Open an async connection and commit or roll back the operation."""
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    connection = await aiosqlite.connect(DB_PATH)
    try:
        yield connection
        await connection.commit()
    except BaseException:
        await connection.rollback()
        raise
    finally:
        await connection.close()


async def init_db() -> None:
    """Create the database tables used by the tools."""
    async with database_connection() as connection:
        await connection.execute(
            """CREATE TABLE IF NOT EXISTS expenses(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT NOT NULL,
                amount REAL NOT NULL,
                category TEXT NOT NULL,
                subcategory TEXT DEFAULT '',
                note TEXT DEFAULT ''
            )"""
        )
        await connection.execute(
            """CREATE TABLE IF NOT EXISTS budgets(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                month TEXT NOT NULL,
                category TEXT NOT NULL,
                subcategory TEXT NOT NULL DEFAULT '',
                budget_amount REAL NOT NULL,
                UNIQUE(month, category, subcategory)
            )"""
        )
