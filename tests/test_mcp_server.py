"""
Basic tests for Strava MCP server functionality
"""

import json
import os
import tempfile
from unittest.mock import patch, MagicMock

import pytest


def test_environment_validation():
    """Test that the server validates required environment variables"""
    with patch.dict(os.environ, {}, clear=True):
        with pytest.raises(ValueError, match="Missing required Strava credentials"):
            from src.strava_mcp_server import StravaClient
            StravaClient()


def test_tool_schema_validation():
    """Test that tool schemas are properly formatted"""
    # Mock the StravaClient to avoid requiring real credentials
    with patch('src.strava_mcp_server.StravaClient') as mock_client:
        mock_client.return_value = MagicMock()
        
        from src.strava_mcp_server import handle_list_tools
        
        # This should run without errors
        import asyncio
        tools = asyncio.run(handle_list_tools())
        
        assert len(tools) == 3
        tool_names = [tool.name for tool in tools]
        assert "get_recent_activities" in tool_names
        assert "get_activity_by_id" in tool_names
        assert "get_activities_by_date_range" in tool_names


def test_activity_data_formatting():
    """Test that activity data is properly formatted"""
    # Mock activity object
    mock_activity = MagicMock()
    mock_activity.id = 12345
    mock_activity.name = "Test Run"
    mock_activity.type = "Run"
    mock_activity.start_date.isoformat.return_value = "2024-01-01T10:00:00Z"
    mock_activity.distance.get_num.return_value = 5000  # 5km in meters
    mock_activity.moving_time.total_seconds.return_value = 1800  # 30 minutes
    
    # Test the data formatting logic would work
    result = {
        "id": mock_activity.id,
        "name": mock_activity.name,
        "type": mock_activity.type,
        "start_date": mock_activity.start_date.isoformat(),
        "distance_km": float(mock_activity.distance.get_num()) / 1000,
        "moving_time_minutes": mock_activity.moving_time.total_seconds() / 60
    }
    
    assert result["id"] == 12345
    assert result["name"] == "Test Run"
    assert result["distance_km"] == 5.0
    assert result["moving_time_minutes"] == 30.0


@pytest.mark.integration
def test_server_startup():
    """Integration test - only runs if credentials are available"""
    if not all([
        os.getenv("STRAVA_CLIENT_ID"),
        os.getenv("STRAVA_CLIENT_SECRET"), 
        os.getenv("STRAVA_REFRESH_TOKEN")
    ]):
        pytest.skip("Strava credentials not available")
    
    from src.strava_mcp_server import StravaClient
    
    # This should not raise an exception if credentials are valid
    client = StravaClient()
    assert client.client is not None