"""
meals_server.py — MCP server backed by TheMealDB

Docs:
- TheMealDB: https://www.themealdb.com/api.php
- MCP Python SDK/Inspector: https://github.com/modelcontextprotocol/python-sdk
"""

from __future__ import annotations

import logging
import sys
from typing import Any, Optional, Union

import httpx
from mcp.server.fastmcp import FastMCP

# I only log to STDERR so I don’t corrupt STDIO JSON-RPC output.
logger = logging.getLogger("meals")
logger.setLevel(logging.INFO)
_handler = logging.StreamHandler(sys.stderr)
_handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
logger.addHandler(_handler)
logger.propagate = False

# I expose tools from an MCP server named "meals".
mcp = FastMCP("meals")

BASE_URL = "https://www.themealdb.com/api/json/v1/1"

# I reuse a single HTTP client for connection pooling and consistent timeouts/headers.
_client = httpx.Client(
    base_url=BASE_URL,
    timeout=15.0,
    headers={"User-Agent": "meals-mcp-homework/1.0"},
)


def _validate_limit(limit: int, *, min_v: int, max_v: int) -> int:
    # I validate limit to keep responses predictable and the tool responsive.
    if not isinstance(limit, int):
        raise ValueError("limit must be an integer")
    if not (min_v <= limit <= max_v):
        raise ValueError(f"limit must be between {min_v} and {max_v}")
    return limit


def _get_json(path: str, params: Optional[dict[str, Any]] = None) -> dict[str, Any]:
    # I convert network/HTTP/JSON issues into clean RuntimeErrors for the MCP client.
    try:
        resp = _client.get(path, params=params)
        resp.raise_for_status()
        return resp.json()
    except httpx.RequestError as e:
        logger.exception("Network error calling TheMealDB: %s", e)
        raise RuntimeError(f"Network error calling TheMealDB: {e}") from e
    except httpx.HTTPStatusError as e:
        logger.exception("HTTP error from TheMealDB: %s", e)
        raise RuntimeError(f"TheMealDB returned HTTP {e.response.status_code}") from e
    except ValueError as e:
        logger.exception("JSON decode error from TheMealDB: %s", e)
        raise RuntimeError("Invalid JSON response from TheMealDB") from e


def _empty_details(meal_id: str = "", message: str = "no matches") -> dict[str, Any]:
    # I return a consistent “details” shape even when nothing is found.
    return {
        "id": meal_id,
        "name": "",
        "category": "",
        "area": "",
        "instructions": message,
        "image": "",
        "source": "",
        "youtube": "",
        "ingredients": [],
    }


def _meal_to_details(meal: dict[str, Any]) -> dict[str, Any]:
    # I normalize TheMealDB’s strIngredientN/strMeasureN fields into a clean list.
    ingredients: list[dict[str, str]] = []
    for i in range(1, 21):
        name = (meal.get(f"strIngredient{i}") or "").strip()
        measure = (meal.get(f"strMeasure{i}") or "").strip()
        if name:
            ingredients.append({"name": name, "measure": measure})

    return {
        "id": meal.get("idMeal") or "",
        "name": meal.get("strMeal") or "",
        "category": meal.get("strCategory") or "",
        "area": meal.get("strArea") or "",
        "instructions": meal.get("strInstructions") or "",
        "image": meal.get("strMealThumb") or "",
        "source": meal.get("strSource") or "",
        "youtube": meal.get("strYoutube") or "",
        "ingredients": ingredients,
    }


@mcp.tool()
def search_meals_by_name(query: str, limit: int = 5) -> list[dict[str, str]]:
    # I search by name using /search.php?s=<query> and return up to `limit` small cards.
    query = (query or "").strip()
    if not query:
        raise ValueError("query cannot be empty")

    _validate_limit(limit, min_v=1, max_v=25)

    data = _get_json("/search.php", params={"s": query})
    meals = data.get("meals")

    if meals is None:
        logger.info("search_meals_by_name: no matches for query=%r", query)
        return []

    return [
        {
            "id": str(m.get("idMeal") or ""),
            "name": m.get("strMeal") or "",
            "area": m.get("strArea") or "",
            "category": m.get("strCategory") or "",
            "thumb": m.get("strMealThumb") or "",
        }
        for m in meals[:limit]
    ]


@mcp.tool()
def meals_by_ingredient(ingredient: str, limit: int = 12) -> list[dict[str, str]]:
    # I filter by ingredient using /filter.php?i=<ingredient> and return up to `limit` small cards.
    ingredient = (ingredient or "").strip()
    if not ingredient:
        raise ValueError("ingredient cannot be empty")

    _validate_limit(limit, min_v=1, max_v=50)

    data = _get_json("/filter.php", params={"i": ingredient})
    meals = data.get("meals")

    if meals is None:
        logger.info("meals_by_ingredient: no matches for ingredient=%r", ingredient)
        return []

    return [
        {
            "id": str(m.get("idMeal") or ""),
            "name": m.get("strMeal") or "",
            "thumb": m.get("strMealThumb") or "",
        }
        for m in meals[:limit]
    ]


@mcp.tool()
def meal_details(id: Union[str, int]) -> dict[str, Any]:
    # I look up a single meal using /lookup.php?i=<id> and return a normalized details object.
    meal_id = str(id).strip()
    if not meal_id:
        raise ValueError("id cannot be empty")

    data = _get_json("/lookup.php", params={"i": meal_id})
    meals = data.get("meals")

    if meals is None:
        logger.info("meal_details: no matches for id=%r", meal_id)
        return _empty_details(meal_id=meal_id)

    return _meal_to_details(meals[0])


@mcp.tool()
def random_meal() -> dict[str, Any]:
    # I fetch a random meal via /random.php and return the same details shape as meal_details().
    data = _get_json("/random.php")
    meals = data.get("meals")

    if meals is None:
        logger.info("random_meal: API returned no meals")
        return _empty_details()

    return _meal_to_details(meals[0])


if __name__ == "__main__":
    try:
        # I run over STDIO so `mcp dev meals_server.py` works cleanly.
        mcp.run(transport="stdio")
    finally:
        _client.close()