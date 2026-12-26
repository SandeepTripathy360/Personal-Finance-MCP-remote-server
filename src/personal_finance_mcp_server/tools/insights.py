"""Async spending insights and budget recommendations."""

from datetime import datetime, timedelta

import aiosqlite

from ..database import database_connection
from ..server import mcp


@mcp.tool()
async def get_top_spending_category(month: str) -> dict:
    """Find the category with the highest total spending in a given month."""
    async with database_connection() as conn:
        conn.row_factory = aiosqlite.Row
        cursor = await conn.execute(
            """SELECT category, SUM(amount) AS total_spent FROM expenses
               WHERE strftime('%Y-%m', date) = ? GROUP BY category
               ORDER BY total_spent DESC LIMIT 1""",
            (month,),
        )
        result = await cursor.fetchone()
        if result is None:
            return {"message": f"No expenses found for {month}."}
        return {
            "month": month,
            "top_category": result["category"],
            "total_spent": round(result["total_spent"], 2),
        }


@mcp.tool()
async def detect_unusual_spending(month: str, threshold: float = 50.0) -> dict:
    """Detect categories where spending increased compared to the previous month."""
    current_date = datetime.strptime(month, "%Y-%m")
    previous_month = (current_date.replace(day=1) - timedelta(days=1)).strftime("%Y-%m")
    async with database_connection() as conn:
        conn.row_factory = aiosqlite.Row
        cursor = await conn.execute(
            """SELECT category, SUM(amount) AS total_spent FROM expenses
               WHERE strftime('%Y-%m', date) = ? GROUP BY category""",
            (month,),
        )
        current_data = {row["category"]: row["total_spent"] for row in await cursor.fetchall()}
        cursor = await conn.execute(
            """SELECT category, SUM(amount) AS total_spent FROM expenses
               WHERE strftime('%Y-%m', date) = ? GROUP BY category""",
            (previous_month,),
        )
        previous_data = {row["category"]: row["total_spent"] for row in await cursor.fetchall()}

    unusual = []
    for category, current_spent in current_data.items():
        previous_spent = previous_data.get(category, 0)
        if previous_spent > 0:
            increase = ((current_spent - previous_spent) / previous_spent) * 100
            if increase >= threshold:
                unusual.append({
                    "category": category,
                    "previous_spending": round(previous_spent, 2),
                    "current_spending": round(current_spent, 2),
                    "increase_percentage": round(increase, 2),
                })
    return {
        "month": month,
        "previous_month": previous_month,
        "threshold_percentage": threshold,
        "unusual_spending": unusual,
        "count": len(unusual),
    }


@mcp.tool()
async def get_spending_patterns(month: str) -> dict:
    """Analyse spending patterns by day of the week and category."""
    async with database_connection() as conn:
        conn.row_factory = aiosqlite.Row
        cursor = await conn.execute(
            """SELECT CASE CAST(strftime('%w', date) AS INTEGER)
                          WHEN 0 THEN 'Sunday' WHEN 1 THEN 'Monday'
                          WHEN 2 THEN 'Tuesday' WHEN 3 THEN 'Wednesday'
                          WHEN 4 THEN 'Thursday' WHEN 5 THEN 'Friday'
                          WHEN 6 THEN 'Saturday' END AS day,
                      SUM(amount) AS total_spent, COUNT(*) AS transaction_count
               FROM expenses WHERE strftime('%Y-%m', date) = ?
               GROUP BY strftime('%w', date) ORDER BY total_spent DESC""",
            (month,),
        )
        daily_patterns = [dict(row) for row in await cursor.fetchall()]
        cursor = await conn.execute(
            """SELECT category, SUM(amount) AS total_spent,
                      COUNT(*) AS transaction_count FROM expenses
               WHERE strftime('%Y-%m', date) = ? GROUP BY category
               ORDER BY total_spent DESC""",
            (month,),
        )
        category_patterns = [dict(row) for row in await cursor.fetchall()]

    if not daily_patterns:
        return {"message": f"No expenses found for {month}."}
    return {
        "month": month,
        "highest_spending_day": daily_patterns[0]["day"],
        "daily_patterns": daily_patterns,
        "category_patterns": category_patterns,
    }


@mcp.tool()
async def get_budget_recommendations(months: int = 3) -> dict:
    """Recommend monthly budgets based on historical category-wise spending."""
    if months <= 0:
        return {"status": "error", "message": "Months must be greater than zero."}
    async with database_connection() as conn:
        conn.row_factory = aiosqlite.Row
        cursor = await conn.execute(
            """SELECT category, SUM(amount) AS total_spent,
                      COUNT(DISTINCT strftime('%Y-%m', date)) AS active_months
               FROM expenses WHERE date >= date('now', ?)
               GROUP BY category ORDER BY total_spent DESC""",
            (f"-{months} months",),
        )
        results = await cursor.fetchall()

    if not results:
        return {"message": "No historical expenses found."}
    recommendations = []
    for row in results:
        average_spending = row["total_spent"] / months
        recommendations.append({
            "category": row["category"],
            "average_monthly_spending": round(average_spending, 2),
            "recommended_budget": round(average_spending * 1.10, 2),
            "active_months": row["active_months"],
        })
    return {"analysis_period_months": months, "recommendations": recommendations}
