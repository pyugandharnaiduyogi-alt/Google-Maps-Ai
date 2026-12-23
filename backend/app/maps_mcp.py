from typing import Any

import httpx

from app.config import get_settings


async def search_places(query: str) -> list[dict[str, Any]]:
    settings = get_settings()
    if not settings.maps_mcp_enabled or not settings.maps_mcp_auth_value:
        return []

    headers = {settings.maps_mcp_auth_header: settings.maps_mcp_auth_value}
    payload = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "tools/call",
        "params": {"name": "search_places", "arguments": {"query": query}},
    }
    async with httpx.AsyncClient(timeout=15) as client:
        response = await client.post(settings.maps_mcp_url, headers=headers, json=payload)
        response.raise_for_status()
        data = response.json()
    return data.get("result", {}).get("places", [])

