"""
AI Insights Service
Generate AI-powered insights and analytics from user data
"""
from typing import List, Dict, Any
import json
from datetime import datetime
from collections import Counter
from config import settings

# Optional OpenAI integration
try:
    from openai import OpenAI
    client = OpenAI(api_key=settings.OPENAI_API_KEY) if settings.OPENAI_API_KEY else None
except ImportError:
    client = None


async def generate_insights(normalized_data: List) -> Dict[str, Any]:
    """
    Generate insights from normalized data
    Combines rule-based analytics with optional AI analysis
    """
    insights = {
        "summary": generate_summary_insights(normalized_data),
        "patterns": detect_patterns(normalized_data),
        "recommendations": generate_recommendations(normalized_data)
    }
    
    # Add AI-powered insights if available
    if client and settings.OPENAI_API_KEY:
        ai_insights = await generate_ai_insights(normalized_data)
        insights["ai_analysis"] = ai_insights
    
    return insights


def generate_summary_insights(data: List) -> Dict[str, Any]:
    """Generate summary statistics"""
    if not data:
        return {
            "total_records": 0,
            "categories": {},
            "platforms": {},
            "date_range": None
        }
    
    # Count by category
    categories = Counter(item.data_category for item in data)
    
    # Count by platform
    platforms = Counter(
        item.normalized_content.get("platform", "unknown")
        for item in data
    )
    
    # Date range
    dates = []
    for item in data:
        date_str = (
            item.normalized_content.get("created_at") or
            item.normalized_content.get("timestamp") or
            item.created_at.isoformat()
        )
        if date_str:
            try:
                dates.append(datetime.fromisoformat(date_str.replace('Z', '+00:00')))
            except:
                pass
    
    date_range = None
    if dates:
        date_range = {
            "earliest": min(dates).isoformat(),
            "latest": max(dates).isoformat()
        }
    
    return {
        "total_records": len(data),
        "categories": dict(categories),
        "platforms": dict(platforms),
        "date_range": date_range
    }


def detect_patterns(data: List) -> List[Dict[str, Any]]:
    """Detect patterns in user data"""
    patterns = []
    
    # Pattern 1: Most active platform
    platforms = [
        item.normalized_content.get("platform")
        for item in data
        if item.normalized_content.get("platform")
    ]
    
    if platforms:
        most_active = Counter(platforms).most_common(1)[0]
        patterns.append({
            "type": "most_active_platform",
            "title": "Most Active Platform",
            "description": f"You are most active on {most_active[0]} with {most_active[1]} items",
            "confidence": 90
        })
    
    # Pattern 2: Posting frequency
    social_posts = [
        item for item in data
        if item.data_category == "social_post"
    ]
    
    if len(social_posts) > 0:
        avg_per_day = len(social_posts) / 30  # Assuming 30-day period
        patterns.append({
            "type": "posting_frequency",
            "title": "Social Media Activity",
            "description": f"You post approximately {avg_per_day:.1f} times per day on social media",
            "confidence": 75
        })
    
    # Pattern 3: Fitness activity
    fitness_data = [
        item for item in data
        if item.data_category == "fitness_activity"
    ]
    
    if len(fitness_data) > 0:
        patterns.append({
            "type": "fitness_activity",
            "title": "Fitness Tracking",
            "description": f"You have {len(fitness_data)} recorded fitness activities",
            "confidence": 85
        })
    
    return patterns


def generate_recommendations(data: List) -> List[Dict[str, Any]]:
    """Generate recommendations based on data"""
    recommendations = []
    
    # Check data coverage
    categories = set(item.data_category for item in data)
    
    if "fitness_activity" not in categories:
        recommendations.append({
            "type": "connect_fitness",
            "title": "Connect Fitness Apps",
            "description": "Link your fitness apps to get health and activity insights",
            "priority": "medium"
        })
    
    if "financial_transactions" not in categories:
        recommendations.append({
            "type": "connect_banking",
            "title": "Connect Banking",
            "description": "Add your banking data for complete financial insights",
            "priority": "low"
        })
    
    # Check for data freshness
    recent_data = [
        item for item in data
        if (datetime.utcnow() - item.created_at).days < 7
    ]
    
    if len(recent_data) < len(data) * 0.2:
        recommendations.append({
            "type": "sync_data",
            "title": "Sync Your Data",
            "description": "Your data hasn't been updated recently. Consider refreshing your connections",
            "priority": "high"
        })
    
    return recommendations


async def generate_ai_insights(data: List) -> Dict[str, Any]:
    """Generate AI-powered insights using OpenAI"""
    if not client:
        return {"error": "AI service not configured"}
    
    # Prepare summary of data for AI analysis
    summary = generate_summary_insights(data)
    
    # Sample some actual content
    sample_content = []
    for item in data[:10]:  # Take first 10 items
        content = item.normalized_content
        sample_content.append({
            "category": item.data_category,
            "platform": content.get("platform", ""),
            "type": content.get("type", "")
        })
    
    prompt = f"""
    Analyze the following personal data summary and provide insights:
    
    Total Records: {summary['total_records']}
    Categories: {json.dumps(summary['categories'])}
    Platforms: {json.dumps(summary['platforms'])}
    Date Range: {json.dumps(summary['date_range'])}
    
    Sample Data: {json.dumps(sample_content)}
    
    Provide:
    1. Key insights about the user's digital footprint
    2. Privacy recommendations
    3. Data usage patterns
    
    Format as JSON with keys: insights, privacy_tips, patterns
    """
    
    try:
        response = client.chat.completions.create(
            model=settings.OPENAI_MODEL,
            messages=[
                {"role": "system", "content": "You are a data privacy and analytics expert."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            max_tokens=1000
        )
        
        ai_response = response.choices[0].message.content
        
        # Try to parse as JSON
        if ai_response:
            try:
                return json.loads(ai_response)
            except:
                return {"raw_analysis": ai_response}
        return {"error": "No response from AI"}
    
    except Exception as e:
        return {"error": str(e)}
