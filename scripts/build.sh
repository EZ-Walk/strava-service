#!/bin/bash
# Build script for Strava MCP Server

set -e

echo "Building Strava MCP Server container..."

# Build the Docker image
docker build -f docker/Dockerfile -t strava-mcp-server:latest .

echo "Container built successfully!"
echo "Image size:"
docker images strava-mcp-server:latest --format "table {{.Repository}}\t{{.Tag}}\t{{.Size}}"

echo ""
echo "To run the container:"
echo "docker run -i --env-file .env strava-mcp-server:latest"
echo ""
echo "Or use docker-compose:"
echo "docker-compose up strava-mcp"