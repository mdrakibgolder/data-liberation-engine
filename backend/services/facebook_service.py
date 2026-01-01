"""
Facebook API Integration Service
Handles OAuth authentication and data fetching from Facebook
"""
import httpx
from urllib.parse import urlencode
from typing import Dict, Any
from datetime import datetime, timedelta
from config import settings
import secrets


oauth_states = {}


def get_authorization_url(user_id: int) -> str:
    """Generate Facebook OAuth authorization URL"""
    state = secrets.token_urlsafe(32)
    oauth_states[state] = {
        "user_id": user_id,
        "created_at": datetime.utcnow()
    }
    
    params = {
        "client_id": settings.FACEBOOK_APP_ID,
        "redirect_uri": settings.FACEBOOK_REDIRECT_URI,
        "state": state,
        "scope": "email,user_posts,user_photos,user_videos"
    }
    
    return f"https://www.facebook.com/v18.0/dialog/oauth?{urlencode(params)}"


def handle_callback(db, code: str, state: str) -> Dict[str, Any]:
    """Handle OAuth callback"""
    if state not in oauth_states:
        raise ValueError("Invalid state parameter")
    
    user_id = oauth_states[state]["user_id"]
    
    # Exchange code for token (sync version for now)
    import requests
    response = requests.get(
        "https://graph.facebook.com/v18.0/oauth/access_token",
        params={
            "client_id": settings.FACEBOOK_APP_ID,
            "client_secret": settings.FACEBOOK_APP_SECRET,
            "redirect_uri": settings.FACEBOOK_REDIRECT_URI,
            "code": code
        }
    )
    
    if response.status_code != 200:
        raise ValueError("Failed to exchange code for token")
    
    tokens = response.json()
    
    # Store connection
    from models import PlatformConnection
    connection = PlatformConnection(
        user_id=user_id,
        platform_name="facebook",
        access_token=tokens["access_token"],
        token_expires_at=datetime.utcnow() + timedelta(seconds=tokens.get("expires_in", 5184000))
    )
    db.add(connection)
    db.commit()
    
    del oauth_states[state]
    
    return {"status": "success"}


async def fetch_user_data(connection) -> Dict[str, Any]:
    """Fetch user's Facebook data"""
    params = {
        "access_token": connection.access_token
    }
    
    async with httpx.AsyncClient() as client:
        # Get user profile
        profile_response = await client.get(
            "https://graph.facebook.com/v18.0/me",
            params={**params, "fields": "id,name,email"}
        )
        
        profile = profile_response.json()
        
        # Get posts
        posts_response = await client.get(
            f"https://graph.facebook.com/v18.0/me/posts",
            params={**params, "fields": "id,message,created_time,likes.summary(true),comments.summary(true)", "limit": 100}
        )
        
        posts = posts_response.json()
        
        # Get photos
        photos_response = await client.get(
            f"https://graph.facebook.com/v18.0/me/photos",
            params={**params, "fields": "id,created_time,name", "limit": 100}
        )
        
        photos = photos_response.json()
    
    return {
        "user": profile,
        "posts": posts.get("data", []),
        "photos": photos.get("data", []),
        "fetched_at": datetime.utcnow().isoformat()
    }
