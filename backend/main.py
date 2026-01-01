from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
import uvicorn
from typing import List

from database import engine, get_db, Base
from auth import get_current_user, create_access_token, authenticate_user
from schemas import (
    UserCreate, UserLogin, Token, User, 
    PlatformConnection, DataExport, DataInsight,
    PlatformType
)
import models
from services import (
    twitter_service, facebook_service, google_fit_service,
    data_normalizer, export_service, ai_insights
)
from config import settings

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Data Liberation Engine",
    description="Export, consolidate, and analyze your personal data from multiple platforms",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001", "http://localhost:3002", "http://127.0.0.1:3000", "http://127.0.0.1:3001", "http://127.0.0.1:3002"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============================================================================
# Authentication Endpoints
# ============================================================================

@app.post("/api/auth/register", response_model=User, tags=["Authentication"])
async def register(user: UserCreate, db: Session = Depends(get_db)):
    """Register a new user"""
    try:
        db_user = db.query(models.User).filter(models.User.email == user.email).first()
        if db_user:
            raise HTTPException(status_code=400, detail="Email already registered")
        
        new_user = models.User.create_user(db, user.email, user.password, user.full_name or "")
        return new_user
    except HTTPException:
        raise
    except Exception as e:
        print(f"Registration error: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Registration failed: {str(e)}")


@app.post("/api/auth/login", response_model=Token, tags=["Authentication"])
async def login(user_login: UserLogin, db: Session = Depends(get_db)):
    """Login and get access token"""
    user = authenticate_user(db, user_login.email, user_login.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token = create_access_token(data={"sub": user.email})
    return {"access_token": access_token, "token_type": "bearer"}


@app.get("/api/auth/me", response_model=User, tags=["Authentication"])
async def get_current_user_info(current_user: models.User = Depends(get_current_user)):
    """Get current user information"""
    return current_user


# ============================================================================
# Platform Connection Endpoints
# ============================================================================

@app.get("/api/platforms", tags=["Platforms"])
async def get_available_platforms():
    """Get list of available platforms for integration"""
    return [
        {"id": "twitter", "name": "Twitter", "icon": "twitter", "category": "social"},
        {"id": "facebook", "name": "Facebook", "icon": "facebook", "category": "social"},
        {"id": "instagram", "name": "Instagram", "icon": "instagram", "category": "social"},
        {"id": "linkedin", "name": "LinkedIn", "icon": "linkedin", "category": "social"},
        {"id": "google_fit", "name": "Google Fit", "icon": "fitness", "category": "fitness"},
        {"id": "fitbit", "name": "Fitbit", "icon": "fitness", "category": "fitness"},
        {"id": "google_drive", "name": "Google Drive", "icon": "cloud", "category": "storage"},
        {"id": "dropbox", "name": "Dropbox", "icon": "cloud", "category": "storage"},
        {"id": "plaid_banking", "name": "Banking (Plaid)", "icon": "bank", "category": "finance"},
    ]


@app.get("/api/auth/{platform}/authorize", tags=["OAuth"])
async def authorize_platform(
    platform: str,
    current_user: models.User = Depends(get_current_user)
):
    """Get OAuth authorization URL for a platform"""
    if platform == "twitter":
        auth_url = twitter_service.get_authorization_url(current_user.id)
    elif platform == "facebook":
        auth_url = facebook_service.get_authorization_url(current_user.id)
    elif platform == "google_fit":
        auth_url = google_fit_service.get_authorization_url(current_user.id)
    else:
        raise HTTPException(status_code=400, detail=f"Platform {platform} not supported")
    
    return {"authorization_url": auth_url}


@app.get("/api/auth/{platform}/callback", tags=["OAuth"])
async def oauth_callback(
    platform: str,
    code: str,
    state: str,
    db: Session = Depends(get_db)
):
    """Handle OAuth callback from platforms"""
    # Verify state and exchange code for token
    if platform == "twitter":
        result = twitter_service.handle_callback(db, code, state)
    elif platform == "facebook":
        result = facebook_service.handle_callback(db, code, state)
    elif platform == "google_fit":
        result = google_fit_service.handle_callback(db, code, state)
    else:
        raise HTTPException(status_code=400, detail=f"Platform {platform} not supported")
    
    return {"status": "success", "platform": platform}


@app.get("/api/connections", tags=["Platforms"])
async def get_user_connections(
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all platform connections for the current user"""
    connections = db.query(models.PlatformConnection).filter(
        models.PlatformConnection.user_id == current_user.id
    ).all()
    
    return connections


@app.delete("/api/connections/{connection_id}", tags=["Platforms"])
async def delete_connection(
    connection_id: int,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Remove a platform connection"""
    connection = db.query(models.PlatformConnection).filter(
        models.PlatformConnection.id == connection_id,
        models.PlatformConnection.user_id == current_user.id
    ).first()
    
    if not connection:
        raise HTTPException(status_code=404, detail="Connection not found")
    
    db.delete(connection)
    db.commit()
    
    return {"status": "deleted"}


# ============================================================================
# Data Fetching Endpoints
# ============================================================================

@app.post("/api/data/fetch/{platform}", tags=["Data"])
async def fetch_platform_data(
    platform: str,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Fetch data from a connected platform"""
    connection = db.query(models.PlatformConnection).filter(
        models.PlatformConnection.user_id == current_user.id,
        models.PlatformConnection.platform_name == platform
    ).first()
    
    if not connection:
        raise HTTPException(status_code=404, detail="Platform not connected")
    
    # Fetch data based on platform
    if platform == "twitter":
        data = await twitter_service.fetch_user_data(connection)
    elif platform == "facebook":
        data = await facebook_service.fetch_user_data(connection)
    elif platform == "google_fit":
        data = await google_fit_service.fetch_user_data(connection)
    else:
        raise HTTPException(status_code=400, detail=f"Data fetching not implemented for {platform}")
    
    # Store raw data
    raw_data_entry = models.RawData(
        user_id=current_user.id,
        platform_id=connection.id,
        data_type=platform,
        raw_content=data
    )
    db.add(raw_data_entry)
    db.commit()
    
    return {"status": "success", "records_fetched": len(data.get("items", []))}


@app.get("/api/data/raw", tags=["Data"])
async def get_raw_data(
    platform: str = "",
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get raw data fetched from platforms"""
    query = db.query(models.RawData).filter(models.RawData.user_id == current_user.id)
    
    if platform:
        query = query.filter(models.RawData.data_type == platform)
    
    data = query.order_by(models.RawData.fetched_at.desc()).limit(100).all()
    return data


@app.post("/api/data/normalize", tags=["Data"])
async def normalize_data(
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Normalize and consolidate data from all platforms"""
    raw_data = db.query(models.RawData).filter(
        models.RawData.user_id == current_user.id
    ).all()
    
    normalized = data_normalizer.normalize_all_data(raw_data)
    
    # Store normalized data
    for item in normalized:
        normalized_entry = models.NormalizedData(
            user_id=current_user.id,
            data_category=item["category"],
            normalized_content=item["data"]
        )
        db.add(normalized_entry)
    
    db.commit()
    
    return {"status": "success", "records_normalized": len(normalized)}


# ============================================================================
# Export Endpoints
# ============================================================================

@app.post("/api/export", tags=["Export"])
async def export_data(
    export_format: str = "json",  # json, csv, xlsx
    platforms: List[str] = [],
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Export user data in specified format"""
    query = db.query(models.NormalizedData).filter(
        models.NormalizedData.user_id == current_user.id
    )
    
    data = query.all()
    
    if export_format == "json":
        file_path = export_service.export_to_json(current_user.id, data)
    elif export_format == "csv":
        file_path = export_service.export_to_csv(current_user.id, data)
    elif export_format == "xlsx":
        file_path = export_service.export_to_excel(current_user.id, data)
    else:
        raise HTTPException(status_code=400, detail="Invalid export format")
    
    return {
        "status": "success",
        "file_path": file_path,
        "download_url": f"/api/download/{file_path.split('/')[-1]}"
    }


# ============================================================================
# Analytics & Insights Endpoints
# ============================================================================

@app.get("/api/insights/summary", tags=["Insights"])
async def get_data_summary(
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get summary statistics of user data"""
    connections = db.query(models.PlatformConnection).filter(
        models.PlatformConnection.user_id == current_user.id
    ).count()
    
    raw_records = db.query(models.RawData).filter(
        models.RawData.user_id == current_user.id
    ).count()
    
    normalized_records = db.query(models.NormalizedData).filter(
        models.NormalizedData.user_id == current_user.id
    ).count()
    
    return {
        "connected_platforms": connections,
        "raw_data_records": raw_records,
        "normalized_records": normalized_records,
        "data_categories": ["social_posts", "fitness_activities", "financial_transactions", "files"]
    }


@app.post("/api/insights/ai-analysis", tags=["Insights"])
async def get_ai_insights(
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Generate AI-powered insights from user data"""
    data = db.query(models.NormalizedData).filter(
        models.NormalizedData.user_id == current_user.id
    ).all()
    
    if not data:
        raise HTTPException(status_code=404, detail="No data available for analysis")
    
    insights = await ai_insights.generate_insights(data)
    
    return insights


@app.get("/api/insights/charts", tags=["Insights"])
async def get_chart_data(
    chart_type: str = "activity_timeline",
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get data formatted for charts"""
    data = db.query(models.NormalizedData).filter(
        models.NormalizedData.user_id == current_user.id
    ).all()
    
    chart_data = data_normalizer.prepare_chart_data(data, chart_type)
    
    return chart_data


# ============================================================================
# Health Check
# ============================================================================

@app.get("/", tags=["Health"])
async def root():
    """API health check"""
    return {
        "status": "online",
        "service": "Data Liberation Engine",
        "version": "1.0.0"
    }


@app.get("/health", tags=["Health"])
async def health_check():
    """Detailed health check"""
    return {
        "status": "healthy",
        "database": "connected",
        "api_version": "1.0.0"
    }


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
