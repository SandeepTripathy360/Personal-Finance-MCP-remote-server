
import json
import asyncio

from ..config import CATEGORIES_PATH
from ..server import mcp

@mcp.tool()
async def get_categories():
    """Return all available expense categories and subcategories."""

    try:
        text = await asyncio.to_thread(CATEGORIES_PATH.read_text, encoding="utf-8")
        categories = json.loads(text)

        return {
            "status": "ok",
            "categories": categories
        }

    except FileNotFoundError:
        return {
            "status": "error",
            "message": "Categories file not found."
        }

    except json.JSONDecodeError:
        return {
            "status": "error",
            "message": "Categories file contains invalid JSON."
        }
