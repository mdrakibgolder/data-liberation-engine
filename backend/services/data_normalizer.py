"""
Data Normalizer Service
Consolidates and normalizes data from different platforms into a unified format
"""
from typing import List, Dict, Any
from datetime import datetime
import pandas as pd


def normalize_all_data(raw_data_entries: List) -> List[Dict[str, Any]]:
    """
    Normalize data from all platforms into a unified format
    """
    normalized_items = []
    
    for entry in raw_data_entries:
        platform = entry.data_type
        raw_content = entry.raw_content
        
        if platform == "twitter":
            normalized_items.extend(normalize_twitter_data(raw_content))
        elif platform == "facebook":
            normalized_items.extend(normalize_facebook_data(raw_content))
        elif platform == "google_fit":
            normalized_items.extend(normalize_fitness_data(raw_content))
    
    return normalized_items


def normalize_twitter_data(data: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Normalize Twitter data to unified format"""
    normalized = []
    
    for tweet in data.get("items", []):
        normalized.append({
            "category": "social_post",
            "data": {
                "id": tweet.get("id"),
                "platform": "twitter",
                "content": tweet.get("text", ""),
                "created_at": tweet.get("created_at"),
                "metrics": {
                    "likes": tweet.get("public_metrics", {}).get("like_count", 0),
                    "retweets": tweet.get("public_metrics", {}).get("retweet_count", 0),
                    "replies": tweet.get("public_metrics", {}).get("reply_count", 0)
                },
                "media": extract_media_urls(tweet.get("entities", {})),
                "type": "tweet"
            }
        })
    
    return normalized


def normalize_facebook_data(data: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Normalize Facebook data to unified format"""
    normalized = []
    
    # Normalize posts
    for post in data.get("posts", []):
        normalized.append({
            "category": "social_post",
            "data": {
                "id": post.get("id"),
                "platform": "facebook",
                "content": post.get("message", ""),
                "created_at": post.get("created_time"),
                "metrics": {
                    "likes": post.get("likes", {}).get("summary", {}).get("total_count", 0),
                    "comments": post.get("comments", {}).get("summary", {}).get("total_count", 0)
                },
                "type": "post"
            }
        })
    
    # Normalize photos
    for photo in data.get("photos", []):
        normalized.append({
            "category": "media",
            "data": {
                "id": photo.get("id"),
                "platform": "facebook",
                "name": photo.get("name", ""),
                "created_at": photo.get("created_time"),
                "type": "photo"
            }
        })
    
    return normalized


def normalize_fitness_data(data: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Normalize fitness data to unified format"""
    normalized = []
    
    # Normalize activities
    for bucket in data.get("activities", []):
        for dataset in bucket.get("dataset", []):
            for point in dataset.get("point", []):
                normalized.append({
                    "category": "fitness_activity",
                    "data": {
                        "platform": "google_fit",
                        "activity_type": point.get("value", [{}])[0].get("intVal", 0),
                        "start_time": convert_nanos_to_datetime(point.get("startTimeNanos")),
                        "end_time": convert_nanos_to_datetime(point.get("endTimeNanos")),
                        "duration_minutes": calculate_duration_minutes(
                            point.get("startTimeNanos"),
                            point.get("endTimeNanos")
                        ),
                        "type": "activity"
                    }
                })
    
    # Normalize steps
    for bucket in data.get("steps", []):
        for dataset in bucket.get("dataset", []):
            for point in dataset.get("point", []):
                normalized.append({
                    "category": "fitness_activity",
                    "data": {
                        "platform": "google_fit",
                        "metric": "steps",
                        "value": point.get("value", [{}])[0].get("intVal", 0),
                        "timestamp": convert_nanos_to_datetime(point.get("startTimeNanos")),
                        "type": "measurement"
                    }
                })
    
    return normalized


def extract_media_urls(entities: Dict) -> List[str]:
    """Extract media URLs from tweet entities"""
    urls = []
    if "media" in entities:
        for media in entities["media"]:
            urls.append(media.get("url", ""))
    return urls


def convert_nanos_to_datetime(nanos: str) -> str:
    """Convert nanoseconds to ISO datetime string"""
    if not nanos:
        return ""
    timestamp = int(nanos) / 1e9
    return datetime.fromtimestamp(timestamp).isoformat()


def calculate_duration_minutes(start_nanos: str, end_nanos: str) -> float:
    """Calculate duration in minutes from nanosecond timestamps"""
    if not start_nanos or not end_nanos:
        return 0
    duration_nanos = int(end_nanos) - int(start_nanos)
    return duration_nanos / 1e9 / 60


def prepare_chart_data(normalized_data: List, chart_type: str) -> Dict[str, Any]:
    """
    Prepare normalized data for visualization
    """
    if chart_type == "activity_timeline":
        return prepare_activity_timeline(normalized_data)
    elif chart_type == "platform_distribution":
        return prepare_platform_distribution(normalized_data)
    elif chart_type == "engagement_metrics":
        return prepare_engagement_metrics(normalized_data)
    else:
        return {}


def prepare_activity_timeline(data: List) -> Dict[str, Any]:
    """Prepare timeline chart data"""
    df = pd.DataFrame([item.normalized_content for item in data])
    
    if df.empty:
        return {"labels": [], "datasets": []}
    
    # Group by date
    try:
        df['date'] = pd.to_datetime(df.get('created_at', df.get('timestamp', '')))
        daily_counts = df.groupby(df['date'].dt.date).size()  # type: ignore[attr-defined]
    except:
        return {"labels": [], "datasets": []}
    
    return {
        "labels": [str(date) for date in daily_counts.index],
        "datasets": [{
            "label": "Daily Activity",
            "data": daily_counts.tolist()
        }]
    }


def prepare_platform_distribution(data: List) -> Dict[str, Any]:
    """Prepare platform distribution chart"""
    df = pd.DataFrame([item.normalized_content for item in data])
    
    if df.empty:
        return {"labels": [], "datasets": []}
    
    platform_counts = df['platform'].value_counts()
    
    return {
        "labels": platform_counts.index.tolist(),
        "datasets": [{
            "label": "Posts by Platform",
            "data": platform_counts.tolist()
        }]
    }


def prepare_engagement_metrics(data: List) -> Dict[str, Any]:
    """Prepare engagement metrics chart"""
    social_posts = [
        item.normalized_content
        for item in data
        if item.data_category == "social_post"
    ]
    
    df = pd.DataFrame(social_posts)
    
    if df.empty or 'metrics' not in df.columns:
        return {"labels": [], "datasets": []}
    
    # Extract metrics
    try:
        metrics_df = pd.json_normalize(df['metrics'].tolist())  # type: ignore
    except:
        return {"labels": [], "datasets": []}
    
    return {
        "labels": ["Likes", "Comments", "Shares"],
        "datasets": [{
            "label": "Total Engagement",
            "data": [
                metrics_df.get('likes', pd.Series([0])).sum(),
                metrics_df.get('comments', pd.Series([0])).sum(),
                metrics_df.get('retweets', metrics_df.get('shares', pd.Series([0]))).sum()
            ]
        }]
    }
