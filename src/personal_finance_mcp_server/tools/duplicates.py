"""Async duplicate expense detection."""

from ..database import database_connection
from ..server import mcp


@mcp.tool()
async def detect_duplicate_expenses(
    date: str,
    amount: float,
    category: str,
    subcategory: str = "",
):
    """Check whether a similar expense already exists."""
    async with database_connection() as connection:
        cursor = await connection.execute(
            """SELECT id, date, amount, category, subcategory, note
               FROM expenses WHERE date = ? AND amount = ? AND category = ?
               AND subcategory = ?""",
            (date, amount, category, subcategory),
        )
        columns = [description[0] for description in cursor.description]
        results = await cursor.fetchall()

    if results:
        return {
            "status": "duplicate_found",
            "message": "Potential duplicate expense detected.",
            "matching_expenses": [dict(zip(columns, row)) for row in results],
        }
    return {"status": "ok", "message": "No matching expense found."}
