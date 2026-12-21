# Strava API Setup Guide

## Step 1: Create a Strava Application

1. Go to https://www.strava.com/settings/api
2. Click "Create App"
3. Fill in the application details:
   - **Application Name**: Your app name (e.g., "Personal MCP Server")
   - **Category**: Choose appropriate category
   - **Club**: Leave blank unless you have a specific club
   - **Website**: Your website or GitHub repo URL
   - **Authorization Callback Domain**: `localhost` (for local development)

4. Click "Create"
5. Note down your **Client ID** and **Client Secret**

## Step 2: Get Authorization Code

1. Replace `YOUR_CLIENT_ID` in this URL with your actual Client ID:
```
https://www.strava.com/oauth/authorize?client_id=YOUR_CLIENT_ID&response_type=code&redirect_uri=http://localhost&approval_prompt=force&scope=read,activity:read_all
```

2. Open this URL in your browser
3. Authorize the application
4. You'll be redirected to `localhost` with a code parameter in the URL
5. Copy the `code` value from the URL

## Step 3: Exchange Code for Tokens

Use this curl command (replace placeholders with your values):

```bash
curl -X POST https://www.strava.com/oauth/token \
  -F client_id=YOUR_CLIENT_ID \
  -F client_secret=YOUR_CLIENT_SECRET \
  -F code=YOUR_AUTHORIZATION_CODE \
  -F grant_type=authorization_code
```

This will return a JSON response with:
- `access_token` (expires in 6 hours)
- `refresh_token` (use this in your .env file)
- `expires_at`

## Step 4: Configure Environment

1. Copy `.env.example` to `.env`
2. Fill in your credentials:
```env
STRAVA_CLIENT_ID=your_client_id
STRAVA_CLIENT_SECRET=your_client_secret
STRAVA_REFRESH_TOKEN=your_refresh_token
```

## Step 5: Test the Connection

Run the MCP server to test:
```bash
python src/strava_mcp_server.py
```

The server will automatically refresh access tokens as needed using your refresh token.