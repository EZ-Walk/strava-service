# Strava Service Plan

## Philosophy
- **Core Vision**: "Who we are and what we want as humans can be actualized through our work. The autonomous enterprise is the tool with which we complete our work."
- **Approach**: Move light and fast - rapid iteration over perfect planning
- **Goal**: Create natural language interface for finding/connecting Strava segments

## Technical Implementation

### Current Setup
- **Location**: `~/Documents/Projects/strava-service`
- **Container Runtime**: OrbStack (lightweight alternative to Docker Desktop)
- **MCP Integration**: Claude Code via Model Context Protocol
- **Python Version**: 3.12+ (required for MCP compatibility)

### Architecture
- Containerized microservice using OrbStack
- API-first design for modularity
- MCP server for Claude Code integration
- Strava API v3 integration via stravalib

### Core Functionality
Natural language prompt → Strava segment discovery/matching

Example: "Find me some challenging climbs similar to Hawk Hill that I haven't done yet"

## Current Status
- ✅ Project directory structure created
- ✅ MCP server configured and connected to Claude Code
- ✅ Strava API credentials configured
- ✅ Python 3.12 virtual environment with dependencies installed
- ⏳ Ready to implement natural language processing and segment discovery

## Next Steps
1. Implement natural language query parsing
2. Build segment discovery algorithms
3. Connect to Notion for extended project context
4. Test and iterate