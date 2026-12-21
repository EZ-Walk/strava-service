#!/usr/bin/env python3
"""
Strava MCP Server
A Model Context Protocol server for Strava API integration
"""

import asyncio
import logging
import os
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional

import httpx
from dotenv import load_dotenv
from mcp.server import NotificationOptions, Server
from mcp.server.models import InitializationOptions
import mcp.server.stdio
import mcp.types as types
from stravalib.client import Client


# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("strava-mcp")

# Initialize MCP server
server = Server("strava-mcp")


class StravaClient:
    """Wrapper for Strava API client with token management"""
    
    def __init__(self):
        self.client_id = os.getenv("STRAVA_CLIENT_ID")
        self.client_secret = os.getenv("STRAVA_CLIENT_SECRET")
        self.refresh_token = os.getenv("STRAVA_REFRESH_TOKEN")
        
        if not all([self.client_id, self.client_secret, self.refresh_token]):
            raise ValueError("Missing required Strava credentials in environment variables")
        
        self.client = Client()
        self._refresh_access_token()
    
    def _refresh_access_token(self):
        """Refresh the access token using the refresh token"""
        try:
            token_response = self.client.refresh_access_token(
                client_id=self.client_id,
                client_secret=self.client_secret,
                refresh_token=self.refresh_token
            )
            self.client.access_token = token_response['access_token']
            logger.info("Access token refreshed successfully")
        except Exception as e:
            logger.error(f"Failed to refresh access token: {e}")
            raise
    
    def get_activities(self, limit: int = 10, before: Optional[datetime] = None, after: Optional[datetime] = None):
        """Get activities with optional date filtering"""
        try:
            activities = self.client.get_activities(limit=limit, before=before, after=after)
            return list(activities)
        except Exception as e:
            logger.error(f"Failed to get activities: {e}")
            self._refresh_access_token()  # Try refreshing token
            activities = self.client.get_activities(limit=limit, before=before, after=after)
            return list(activities)
    
    def get_activity(self, activity_id: int):
        """Get detailed activity by ID"""
        try:
            return self.client.get_activity(activity_id)
        except Exception as e:
            logger.error(f"Failed to get activity {activity_id}: {e}")
            self._refresh_access_token()  # Try refreshing token
            return self.client.get_activity(activity_id)


# Initialize Strava client
strava_client = StravaClient()


@server.list_tools()
async def handle_list_tools() -> list[types.Tool]:
    """List available tools"""
    return [
        types.Tool(
            name="get_recent_activities",
            description="Get recent Strava activities",
            inputSchema={
                "type": "object",
                "properties": {
                    "days": {
                        "type": "integer",
                        "description": "Number of days back to fetch activities (default: 7)",
                        "default": 7
                    },
                    "limit": {
                        "type": "integer",
                        "description": "Maximum number of activities to return (default: 10)",
                        "default": 10
                    }
                }
            }
        ),
        types.Tool(
            name="get_activity_by_id",
            description="Get detailed information about a specific Strava activity",
            inputSchema={
                "type": "object",
                "properties": {
                    "activity_id": {
                        "type": "integer",
                        "description": "The ID of the activity to retrieve",
                        "required": True
                    }
                },
                "required": ["activity_id"]
            }
        ),
        types.Tool(
            name="get_activities_by_date_range",
            description="Get Strava activities within a specific date range",
            inputSchema={
                "type": "object",
                "properties": {
                    "start_date": {
                        "type": "string",
                        "description": "Start date in YYYY-MM-DD format",
                        "required": True
                    },
                    "end_date": {
                        "type": "string",
                        "description": "End date in YYYY-MM-DD format",
                        "required": True
                    },
                    "limit": {
                        "type": "integer",
                        "description": "Maximum number of activities to return (default: 50)",
                        "default": 50
                    }
                },
                "required": ["start_date", "end_date"]
            }
        )
    ]


@server.call_tool()
async def handle_call_tool(name: str, arguments: dict) -> list[types.TextContent]:
    """Handle tool calls"""
    
    try:
        if name == "get_recent_activities":
            days = arguments.get("days", 7)
            limit = arguments.get("limit", 10)
            
            after_date = datetime.now() - timedelta(days=days)
            activities = strava_client.get_activities(limit=limit, after=after_date)
            
            result = []
            for activity in activities:
                result.append({
                    "id": activity.id,
                    "name": activity.name,
                    "type": activity.type,
                    "start_date": activity.start_date.isoformat() if activity.start_date else None,
                    "distance_km": float(activity.distance.get_num()) / 1000 if activity.distance else None,
                    "moving_time_minutes": activity.moving_time.total_seconds() / 60 if activity.moving_time else None,
                    "total_elevation_gain_m": float(activity.total_elevation_gain.get_num()) if activity.total_elevation_gain else None,
                    "average_speed_kmh": float(activity.average_speed.get_num()) * 3.6 if activity.average_speed else None
                })
            
            return [types.TextContent(
                type="text",
                text=f"Found {len(result)} activities from the last {days} days:\n\n" + 
                     "\n".join([f"• {act['name']} ({act['type']}) - {act['distance_km']:.1f}km on {act['start_date'][:10] if act['start_date'] else 'Unknown date'}" 
                               for act in result])
            )]
        
        elif name == "get_activity_by_id":
            activity_id = arguments["activity_id"]
            activity = strava_client.get_activity(activity_id)
            
            result = {
                "id": activity.id,
                "name": activity.name,
                "type": activity.type,
                "start_date": activity.start_date.isoformat() if activity.start_date else None,
                "distance_km": float(activity.distance.get_num()) / 1000 if activity.distance else None,
                "moving_time_minutes": activity.moving_time.total_seconds() / 60 if activity.moving_time else None,
                "elapsed_time_minutes": activity.elapsed_time.total_seconds() / 60 if activity.elapsed_time else None,
                "total_elevation_gain_m": float(activity.total_elevation_gain.get_num()) if activity.total_elevation_gain else None,
                "average_speed_kmh": float(activity.average_speed.get_num()) * 3.6 if activity.average_speed else None,
                "max_speed_kmh": float(activity.max_speed.get_num()) * 3.6 if activity.max_speed else None,
                "average_heartrate": activity.average_heartrate,
                "max_heartrate": activity.max_heartrate,
                "description": activity.description,
                "location_city": activity.location_city,
                "location_state": activity.location_state,
                "location_country": activity.location_country
            }
            
            return [types.TextContent(
                type="text",
                text=f"Activity Details:\n\n" +
                     f"Name: {result['name']}\n" +
                     f"Type: {result['type']}\n" +
                     f"Date: {result['start_date'][:10] if result['start_date'] else 'Unknown'}\n" +
                     f"Distance: {result['distance_km']:.2f} km\n" +
                     f"Moving Time: {result['moving_time_minutes']:.1f} minutes\n" +
                     f"Elevation Gain: {result['total_elevation_gain_m']:.0f} m\n" +
                     f"Average Speed: {result['average_speed_kmh']:.1f} km/h\n" +
                     f"Location: {', '.join(filter(None, [result['location_city'], result['location_state'], result['location_country']]))}"
            )]
        
        elif name == "get_activities_by_date_range":
            start_date = datetime.fromisoformat(arguments["start_date"])
            end_date = datetime.fromisoformat(arguments["end_date"])
            limit = arguments.get("limit", 50)
            
            activities = strava_client.get_activities(limit=limit, after=start_date, before=end_date)
            
            result = []
            for activity in activities:
                result.append({
                    "id": activity.id,
                    "name": activity.name,
                    "type": activity.type,
                    "start_date": activity.start_date.isoformat() if activity.start_date else None,
                    "distance_km": float(activity.distance.get_num()) / 1000 if activity.distance else None,
                    "moving_time_minutes": activity.moving_time.total_seconds() / 60 if activity.moving_time else None
                })
            
            return [types.TextContent(
                type="text",
                text=f"Found {len(result)} activities between {start_date.date()} and {end_date.date()}:\n\n" +
                     "\n".join([f"• {act['name']} ({act['type']}) - {act['distance_km']:.1f}km on {act['start_date'][:10] if act['start_date'] else 'Unknown date'}" 
                               for act in result])
            )]
        
        else:
            raise ValueError(f"Unknown tool: {name}")
            
    except Exception as e:
        logger.error(f"Error in tool {name}: {e}")
        return [types.TextContent(
            type="text",
            text=f"Error: {str(e)}"
        )]


async def main():
    """Main server function"""
    # Run the server using stdio transport
    async with mcp.server.stdio.stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            InitializationOptions(
                server_name="strava-mcp",
                server_version="0.1.0",
                capabilities=server.get_capabilities(
                    notification_options=NotificationOptions(),
                    experimental_capabilities={},
                )
            )
        )


if __name__ == "__main__":
    asyncio.run(main())