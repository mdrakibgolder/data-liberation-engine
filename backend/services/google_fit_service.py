"""
Google Fit API Integration Service
Handles OAuth authentication and fitness data fetching
"""
import httpx
from urllib.parse import urlencode
from typing import Dict, Any
from datetime import datetime, timedelta
from config import settings
import secrets


oauth_states = {}


def get_authorization_url(user_id: int) -> str:
    """Generate Google OAuth authorization URL"""
    state = secrets.token_urlsafe(32)
    oauth_states[state] = {
        "user_id": user_id,
        "created_at": datetime.utcnow()
    }
    
    params = {
        "client_id": settings.GOOGLE_CLIENT_ID,
        "redirect_uri": settings.GOOGLE_REDIRECT_URI,
        "response_type": "code",
        "scope": "https://www.googleapis.com/auth/fitness.activity.read https://www.googleapis.com/auth/fitness.location.read",
        "state": state,
        "access_type": "offline",
        "prompt": "consent"
    }
    
    return f"https://accounts.google.com/o/oauth2/v2/auth?{urlencode(params)}"


def handle_callback(db, code: str, state: str) -> Dict[str, Any]:
    """Handle OAuth callback"""
    if state not in oauth_states:
        raise ValueError("Invalid state parameter")
    
    user_id = oauth_states[state]["user_id"]
    
    # Exchange code for token
    import requests
    response = requests.post(
        "https://oauth2.googleapis.com/token",
        data={
            "code": code,
            "client_id": settings.GOOGLE_CLIENT_ID,
            "client_secret": settings.GOOGLE_CLIENT_SECRET,
            "redirect_uri": settings.GOOGLE_REDIRECT_URI,
            "grant_type": "authorization_code"
        }
    )
    
    if response.status_code != 200:
        raise ValueError("Failed to exchange code for token")
    
    tokens = response.json()
    
    # Store connection
    from models import PlatformConnection
    connection = PlatformConnection(
        user_id=user_id,
        platform_name="google_fit",
        access_token=tokens["access_token"],
        refresh_token=tokens.get("refresh_token"),
        token_expires_at=datetime.utcnow() + timedelta(seconds=tokens["expires_in"])
    )
    db.add(connection)
    db.commit()
    
    del oauth_states[state]
    
    return {"status": "success"}


async def fetch_user_data(connection) -> Dict[str, Any]:
    """Fetch fitness data from Google Fit"""
    headers = {
        "Authorization": f"Bearer {connection.access_token}"
    }
    
    # Get data for last 30 days
    end_time = datetime.utcnow()
    start_time = end_time - timedelta(days=30)
    
    # Convert to nanoseconds
    start_time_ns = int(start_time.timestamp() * 1e9)
    end_time_ns = int(end_time.timestamp() * 1e9)
    
    async with httpx.AsyncClient() as client:
        # Get activity segments
        activities_response = await client.post(
            "https://www.googleapis.com/fitness/v1/users/me/dataset:aggregate",
            headers=headers,
            json={
                "aggregateBy": [{
                    "dataTypeName": "com.google.activity.segment"
                }],
                "bucketByTime": {"durationMillis": 86400000},  # 1 day
                "startTimeMillis": start_time_ns // 1000000,
                "endTimeMillis": end_time_ns // 1000000
            }
        )
        
        activities = activities_response.json()
        
        # Get step count
        steps_response = await client.post(
            "https://www.googleapis.com/fitness/v1/users/me/dataset:aggregate",
            headers=headers,
            json={
                "aggregateBy": [{
                    "dataTypeName": "com.google.step_count.delta"
                }],
                "bucketByTime": {"durationMillis": 86400000},
                "startTimeMillis": start_time_ns // 1000000,
                "endTimeMillis": end_time_ns // 1000000
            }
        )
        
        steps = steps_response.json()
    
    return {
        "activities": activities.get("bucket", []),
        "steps": steps.get("bucket", []),
        "date_range": {
            "start": start_time.isoformat(),
            "end": end_time.isoformat()
        },
        "fetched_at": datetime.utcnow().isoformat()
    }
