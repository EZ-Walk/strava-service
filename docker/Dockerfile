FROM python:3.11-alpine

# Install build dependencies for Python packages
RUN apk add --no-cache gcc musl-dev libffi-dev

WORKDIR /app

# Copy requirements first for better caching
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Clean up build dependencies to reduce image size
RUN apk del gcc musl-dev libffi-dev

# Copy source code
COPY src/ ./src/
COPY .env* ./

# Create non-root user for security
RUN adduser -D -s /bin/sh strava
USER strava

# Run the MCP server
CMD ["python", "src/strava_mcp_server.py"]