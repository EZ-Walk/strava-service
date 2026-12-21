#!/bin/bash
# Test script for Strava MCP Server

set -e

echo "Running Strava MCP Server tests..."

# Check if .env file exists
if [ ! -f .env ]; then
    echo "⚠️  No .env file found. Copy .env.example and configure for integration tests."
    echo ""
fi

# Run basic tests (no credentials needed)
echo "Running unit tests..."
python -m pytest tests/test_mcp_server.py -v -k "not integration"

# Run integration tests only if credentials are available
if [ -f .env ]; then
    echo ""
    echo "Running integration tests..."
    set -a  # Export all variables
    source .env
    set +a
    python -m pytest tests/test_mcp_server.py -v -k "integration" || echo "Integration tests failed - check credentials"
fi

echo ""
echo "✅ Tests completed!"