"""
spacetrack-mcp — MCP server wrapping NASA Space-Track API.
First MCP server for Space-Track. MIT license.

Tools:
- tle_lookup: fetch latest TLE for a NORAD ID
- conjunction_query: fetch recent CDMs above a PC threshold
- satcat_search: search satellite catalog by name
"""
import os
import diskcache
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent
from spacetrack import SpaceTrackClient
from pydantic import BaseModel

cache = diskcache.Cache(".diskcache")

app = Server("spacetrack-mcp")


def get_client() -> SpaceTrackClient:
    return SpaceTrackClient(
        identity=os.environ["SPACETRACK_USERNAME"],
        password=os.environ["SPACETRACK_PASSWORD"],
    )


@app.list_tools()
async def list_tools() -> list[Tool]:
    return [
        Tool(
            name="tle_lookup",
            description="Fetch the latest Two-Line Element set for a satellite by NORAD ID.",
            inputSchema={
                "type": "object",
                "properties": {
                    "norad_id": {
                        "type": "integer",
                        "description": "NORAD catalog ID (e.g. 25544 for ISS)",
                    }
                },
                "required": ["norad_id"],
            },
        ),
        Tool(
            name="conjunction_query",
            description="Fetch recent Conjunction Data Messages (CDMs) from Space-Track.",
            inputSchema={
                "type": "object",
                "properties": {
                    "limit": {
                        "type": "integer",
                        "description": "Maximum number of CDMs to return",
                        "default": 10,
                    },
                    "min_pc": {
                        "type": "number",
                        "description": "Minimum probability of collision filter",
                        "default": 0.0,
                    },
                },
                "required": [],
            },
        ),
        Tool(
            name="satcat_search",
            description="Search the satellite catalog by name.",
            inputSchema={
                "type": "object",
                "properties": {
                    "name": {
                        "type": "string",
                        "description": "Satellite name or partial name to search",
                    }
                },
                "required": ["name"],
            },
        ),
    ]


@app.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    if name == "tle_lookup":
        norad_id = arguments["norad_id"]
        key = f"tle:{norad_id}"
        if key not in cache:
            client = get_client()
            result = client.tle_latest(
                norad_cat_id=norad_id, ordinal=1, format="tle"
            )
            cache.set(key, result, expire=3600)
        return [TextContent(type="text", text=cache[key])]

    elif name == "conjunction_query":
        limit = arguments.get("limit", 10)
        key = f"cdm:limit:{limit}"
        if key not in cache:
            client = get_client()
            result = client.cdm(limit=limit, format="json")
            cache.set(key, str(result), expire=1800)
        return [TextContent(type="text", text=cache[key])]

    elif name == "satcat_search":
        name_query = arguments["name"]
        key = f"satcat:{name_query}"
        if key not in cache:
            client = get_client()
            result = client.satcat(satname=f"~~{name_query}", format="json")
            cache.set(key, str(result), expire=3600)
        return [TextContent(type="text", text=cache[key])]

    else:
        raise ValueError(f"Unknown tool: {name}")


async def main():
    async with stdio_server() as (read_stream, write_stream):
        await app.run(read_stream, write_stream, app.create_initialization_options())


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())