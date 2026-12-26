"""Async spending anomaly detection."""

import statistics

from ..database import database_connection
from ..server import mcp


@mcp.tool()
async def detect_spending_anomalies(start_date: str, end_date: str, threshold: float = 2.0):
    """Detect unusually high expenses using historical category spending."""
    if threshold <= 0:
        return {"status": "error", "message": "Threshold must be greater than zero."}

    async with database_connection() as connection:
        cursor = await connection.execute(
            "SELECT category, amount FROM expenses WHERE date < ?", (start_date,)
        )
        historical_data = await cursor.fetchall()
        cursor = await connection.execute(
            """SELECT id, date, amount, category, subcategory, note
               FROM expenses WHERE date BETWEEN ? AND ?""",
            (start_date, end_date),
        )
        current_expenses = await cursor.fetchall()

    category_history = {}
    for category, amount in historical_data:
        category_history.setdefault(category, []).append(amount)

    anomalies = []
    for expense_id, expense_date, amount, category, subcategory, note in current_expenses:
        history = category_history.get(category, [])
        if len(history) < 2:
            continue
        mean_amount = statistics.mean(history)
        std_dev = statistics.stdev(history)
        if std_dev == 0:
            continue
        z_score = (amount - mean_amount) / std_dev
        if z_score >= threshold:
            anomalies.append({
                "expense_id": expense_id,
                "date": expense_date,
                "amount": amount,
                "category": category,
                "subcategory": subcategory,
                "note": note,
                "historical_average": round(mean_amount, 2),
                "z_score": round(z_score, 2),
                "reason": "Expense is significantly higher than historical category spending.",
            })

    return {"status": "ok", "total_anomalies": len(anomalies), "anomalies": anomalies}
