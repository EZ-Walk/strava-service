# Strava MCP Server

A lightweight Model Context Protocol (MCP) server for Strava API integration, enabling natural language queries about your activities through Claude Code.

## Features

- 🏃 **Activity Queries**: Get recent activities, specific activity details, date range filtering
- 🔑 **Auto Token Refresh**: Handles Strava OAuth token expiration automatically  
- 🐳 **Containerized**: Lightweight Alpine-based Docker container (~50MB)
- 🔧 **Claude Code Ready**: Direct integration with Claude Code MCP

## Quick Start

### 1. Set up Strava API credentials
```bash
cp .env.example .env
# Edit .env with your Strava API credentials (see docs/strava_setup.md)
```

### 2. Choose your deployment method

**Option A: Direct Python**
```bash
pip install -r requirements.txt
python src/strava_mcp_server.py
```

**Option B: Docker Container**
```bash
./scripts/build.sh
docker run -i --env-file .env strava-mcp-server:latest
```

### 3. Integrate with Claude Code
Add to your `~/.config/claude/claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "strava": {
      "command": "python",
      "args": ["/path/to/strava-service/src/strava_mcp_server.py"],
      "env": {
        "STRAVA_CLIENT_ID": "your_client_id",
        "STRAVA_CLIENT_SECRET": "your_client_secret", 
        "STRAVA_REFRESH_TOKEN": "your_refresh_token"
      }
    }
  }
}
```

## Available Tools

- `get_recent_activities(days, limit)` - Get activities from recent days
- `get_activity_by_id(activity_id)` - Get detailed activity information
- `get_activities_by_date_range(start_date, end_date, limit)` - Filter by date range

## Documentation

- [`docs/strava_setup.md`](docs/strava_setup.md) - Strava API credentials setup
- [`docs/claude_code_integration.md`](docs/claude_code_integration.md) - Claude Code MCP integration
- [`CONTEXT.md`](CONTEXT.md) - Project context and development notes

## Testing

```bash
./scripts/test.sh
```

## Vision

Part of the autonomous enterprise experiment - using AI to bridge human intent with Strava data through natural language queries.