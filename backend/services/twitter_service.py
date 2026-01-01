"""
Twitter API Integration Service
Handles OAuth authentication and data fetching from Twitter
"""
import httpx
from urllib.parse import urlencode
from typing import Dict, Any
from datetime import datetime, timedelta
from config import settings
import secrets


# OAuth state storage (use Redis in production)
oauth_states = {}


def get_authorization_url(user_id: int) -> str:
    """Generate Twitter OAuth 2.0 authorization URL"""
    state = secrets.token_urlsafe(32)
    oauth_states[state] = {
        "user_id": user_id,
        "created_at": datetime.utcnow()
    }
    
    params = {
        "response_type": "code",
        "client_id": settings.TWITTER_CLIENT_ID,
        "redirect_uri": settings.TWITTER_REDIRECT_URI,
        "scope": "tweet.read users.read offline.access",
        "state": state,
        "code_challenge": "challenge",
        "code_challenge_method": "plain"
    }
    
    return f"https://twitter.com/i/oauth2/authorize?{urlencode(params)}"


async def handle_callback(db, code: str, state: str) -> Dict[str, Any]:
    """Handle OAuth callback and exchange code for access token"""
    if state not in oauth_states:
        raise ValueError("Invalid state parameter")
    
    user_id = oauth_states[state]["user_id"]
    
    # Exchange code for token
    if not settings.TWITTER_CLIENT_ID or not settings.TWITTER_CLIENT_SECRET:
        raise ValueError("Twitter API credentials not configured")
    
    async with httpx.AsyncClient() as client:
        response = await client.post(
            "https://api.twitter.com/2/oauth2/token",
            data={
                "code": code,
                "grant_type": "authorization_code",
                "client_id": settings.TWITTER_CLIENT_ID,
                "redirect_uri": settings.TWITTER_REDIRECT_URI,
                "code_verifier": "challenge"
            },
            auth=(settings.TWITTER_CLIENT_ID, settings.TWITTER_CLIENT_SECRET)
        )
    
    if response.status_code != 200:
        raise ValueError("Failed to exchange code for token")
    
    tokens = response.json()
    
    # Store connection in database
    from models import PlatformConnection
    connection = PlatformConnection(
        user_id=user_id,
        platform_name="twitter",
        access_token=tokens["access_token"],
        refresh_token=tokens.get("refresh_token"),
        token_expires_at=datetime.utcnow() + timedelta(seconds=tokens["expires_in"])
    )
    db.add(connection)
    db.commit()
    
    del oauth_states[state]
    
    return {"status": "success"}


async def fetch_user_data(connection) -> Dict[str, Any]:
    """Fetch user's Twitter data"""
    headers = {
        "Authorization": f"Bearer {connection.access_token}"
    }
    
    async with httpx.AsyncClient() as client:
        # Get user info
        user_response = await client.get(
            "https://api.twitter.com/2/users/me",
            headers=headers
        )
        
        user_data = user_response.json()
        user_id = user_data["data"]["id"]
        
        # Get tweets
        tweets_response = await client.get(
            f"https://api.twitter.com/2/users/{user_id}/tweets",
            headers=headers,
            params={
                "max_results": 100,
                "tweet.fields": "created_at,public_metrics,entities"
            }
        )
        
        tweets = tweets_response.json()
    
    return {
        "user": user_data,
        "items": tweets.get("data", []),
        "fetched_at": datetime.utcnow().isoformat()
    }


async def refresh_access_token(connection):
    """Refresh expired access token"""
    if not settings.TWITTER_CLIENT_ID or not settings.TWITTER_CLIENT_SECRET:
        raise ValueError("Twitter API credentials not configured")
    
    async with httpx.AsyncClient() as client:
        response = await client.post(
            "https://api.twitter.com/2/oauth2/token",
            data={
                "grant_type": "refresh_token",
                "refresh_token": connection.refresh_token,
                "client_id": settings.TWITTER_CLIENT_ID
            },
            auth=(settings.TWITTER_CLIENT_ID, settings.TWITTER_CLIENT_SECRET)
        )
    
    if response.status_code == 200:
        tokens = response.json()
        return tokens["access_token"]
    
    return None
