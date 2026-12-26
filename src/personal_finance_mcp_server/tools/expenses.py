"""Expense management tools backed by async SQLite operations."""

from ..database import database_connection
from ..server import mcp


@mcp.tool()
async def add_expense(
    date: str,
    amount: float,
    category: str,
    subcategory: str = "",
    note: str = "",
):
    """Add an expense and ensure it has a useful note.

    Date, amount, and category are required. If this tool returns
    ``missing_fields``, ask the user for all listed details in one follow-up;
    do not guess or save the expense until they are provided.

    If the user describes the purchase but does not explicitly provide a note,
    write a short factual note using only details from their request. Never
    invent a merchant, item, or purpose. If no description is available, the
    function creates a neutral note from the category and subcategory.
    """
    missing_fields = []
    if not isinstance(date, str) or not date.strip():
        missing_fields.append("date")
    if amount is None:
        missing_fields.append("amount")
    if not isinstance(category, str) or not category.strip():
        missing_fields.append("category")
    if missing_fields:
        return {
            "status": "needs_input",
            "message": "Please ask the user for all missing required details before saving.",
            "missing_fields": missing_fields,
        }

    if amount <= 0:
        return {"status": "error", "message": "Expense amount must be greater than zero."}

    note = (note or "").strip()
    note_generated = not note
    if note_generated:
        category_label = category.strip().replace("_", " ").title()
        subcategory_label = (subcategory or "").strip().replace("_", " ").title()
        label = f"{category_label} / {subcategory_label}" if subcategory_label else category_label
        note = f"{label} expense"

    async with database_connection() as connection:
        cursor = await connection.execute(
            "INSERT INTO expenses(date, amount, category, subcategory, note) VALUES (?,?,?,?,?)",
            (date, amount, category, subcategory, note),
        )
        return {
            "status": "ok",
            "id": cursor.lastrowid,
            "note": note,
            "note_generated": note_generated,
        }


@mcp.tool()
async def list_expenses(start_date: str, end_date: str):
    """List expense entries within an inclusive date range."""
    async with database_connection() as connection:
        cursor = await connection.execute(
            """SELECT id, date, amount, category, subcategory, note
               FROM expenses WHERE date BETWEEN ? AND ? ORDER BY id ASC""",
            (start_date, end_date),
        )
        columns = [description[0] for description in cursor.description]
        rows = await cursor.fetchall()
        return [dict(zip(columns, row)) for row in rows]


@mcp.tool()
async def summarize(start_date: str, end_date: str, category: str | None = None):
    """Summarize expenses by category within an inclusive date range."""
    query = """SELECT category, SUM(amount) AS total_amount
               FROM expenses WHERE date BETWEEN ? AND ?"""
    parameters = [start_date, end_date]
    if category:
        query += " AND category = ?"
        parameters.append(category)
    query += " GROUP BY category ORDER BY category ASC"

    async with database_connection() as connection:
        cursor = await connection.execute(query, parameters)
        columns = [description[0] for description in cursor.description]
        rows = await cursor.fetchall()
        return [dict(zip(columns, row)) for row in rows]


@mcp.tool()
async def find_expense(
    amount: float | None = None,
    keyword: str | None = None,
    category: str | None = None,
    start_date: str | None = None,
    end_date: str | None = None,
):
    """Find expenses using amount, description, category or date range."""
    query = """
        SELECT id, date, amount, category, subcategory, note
        FROM expenses WHERE 1=1
    """
    parameters = []
    if amount is not None:
        query += " AND amount = ?"
        parameters.append(amount)
    if keyword:
        query += """
            AND (LOWER(note) LIKE LOWER(?) OR LOWER(category) LIKE LOWER(?)
                 OR LOWER(subcategory) LIKE LOWER(?))
        """
        search_term = f"%{keyword}%"
        parameters.extend([search_term] * 3)
    if category:
        query += " AND LOWER(category) = LOWER(?)"
        parameters.append(category)
    if start_date:
        query += " AND date >= ?"
        parameters.append(start_date)
    if end_date:
        query += " AND date <= ?"
        parameters.append(end_date)
    query += " ORDER BY date DESC"

    async with database_connection() as connection:
        cursor = await connection.execute(query, parameters)
        columns = [description[0] for description in cursor.description]
        rows = await cursor.fetchall()
        return [dict(zip(columns, row)) for row in rows]


@mcp.tool()
async def update_expense(
    expense_id: int,
    date: str | None = None,
    amount: float | None = None,
    category: str | None = None,
    subcategory: str | None = None,
    note: str | None = None,
):
    """Update one or more fields of an existing expense."""
    updates = {
        key: value
        for key, value in {
            "date": date,
            "amount": amount,
            "category": category,
            "subcategory": subcategory,
            "note": note,
        }.items()
        if value is not None
    }
    if not updates:
        return {"status": "error", "message": "No fields provided for update."}
    if "amount" in updates and updates["amount"] <= 0:
        return {"status": "error", "message": "Expense amount must be greater than zero."}

    set_clause = ", ".join(f"{column} = ?" for column in updates)
    query = f"UPDATE expenses SET {set_clause} WHERE id = ?"
    parameters = list(updates.values()) + [expense_id]
    async with database_connection() as connection:
        cursor = await connection.execute(query, parameters)
        if cursor.rowcount == 0:
            return {"status": "error", "message": f"Expense ID {expense_id} not found."}
        return {
            "status": "ok",
            "message": f"Expense ID {expense_id} updated successfully.",
            "updated_fields": updates,
        }


@mcp.tool()
async def delete_expense(expense_id: int):
    """Delete an expense using its unique ID."""
    async with database_connection() as connection:
        cursor = await connection.execute("SELECT 1 FROM expenses WHERE id = ?", (expense_id,))
        if await cursor.fetchone() is None:
            return {"status": "error", "message": f"Expense ID {expense_id} not found."}
        await connection.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
        return {"status": "ok", "message": f"Expense ID {expense_id} deleted successfully."}
