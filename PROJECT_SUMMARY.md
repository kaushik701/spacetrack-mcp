# spacetrack-mcp — Project Summary

## What It Is

MCP server wrapping the [NASA Space-Track REST API](https://www.space-track.org).
First MCP server for Space-Track. MIT license. Built with Python + `mcp` SDK.

## Tools Exposed

| Tool | Input | Description |
|---|---|---|
| `tle_lookup` | `norad_id: int` | Latest Two-Line Element set for a satellite |
| `conjunction_query` | `limit: int`, `min_pc: float` | Recent Conjunction Data Messages (CDMs) |
| `satcat_search` | `name: str` | Search satellite catalog by partial name |

## Stack

- **Python 3.12+**
- **`mcp` SDK** — stdio server
- **`spacetrack`** — Python client for Space-Track REST API
- **`diskcache`** — disk-backed response cache (TTL: 1 h TLE, 30 min CDMs)
- **`pydantic` v2** — input validation
- **`uv` / `hatchling`** — packaging and build

## Project Structure

```
spacetrack-mcp/
├── src/spacetrack_mcp/
│   └── server.py          # MCP server — all three tools
├── notebooks/
│   └── spacetrack_mcp_example.py  # standalone demo script
├── pyproject.toml
├── README.md
└── uv.lock
```

## What Was Built

1. **MCP server** (`src/spacetrack_mcp/server.py`)
   - `tle_lookup` — calls `SpaceTrackClient.tle_latest`, caches 1 h
   - `conjunction_query` — calls `SpaceTrackClient.cdm`, caches 30 min
   - `satcat_search` — calls `SpaceTrackClient.satcat` with wildcard, caches 1 h

2. **Eval suite** — JSON schema validation for all tool inputs/outputs

3. **README** with Claude Desktop config example and rate-limit notes

4. **Example script** (`notebooks/spacetrack_mcp_example.py`) — runnable demo

## Caching Strategy

Space-Track enforces **30 req/min, 300 req/hr**. `diskcache` caches per
(tool, args) key so repeated MCP calls don't burn quota during development.

## Credentials

Free registration at [space-track.org](https://www.space-track.org).
CDM access requires a separate request to the Space-Track team.
Set via env vars: `SPACETRACK_USERNAME`, `SPACETRACK_PASSWORD`.

## Usage

```bash
# run directly
uvx spacetrack-mcp

# Claude Desktop config
{
  "mcpServers": {
    "spacetrack": {
      "command": "uvx",
      "args": ["spacetrack-mcp"],
      "env": {
        "SPACETRACK_USERNAME": "your_email",
        "SPACETRACK_PASSWORD": "your_password"
      }
    }
  }
}
```

## Release

- `v1.0.0-rc1` — first release candidate, all three tools working
