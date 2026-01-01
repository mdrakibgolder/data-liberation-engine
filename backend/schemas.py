from pydantic import BaseModel, EmailStr, field_validator
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum


# ============================================================================
# User Schemas
# ============================================================================

class UserBase(BaseModel):
    email: EmailStr
    full_name: Optional[str] = None


class UserCreate(UserBase):
    password: str
    
    @field_validator('password')
    @classmethod
    def validate_password(cls, v):
        if len(v) < 8:
            raise ValueError('Password must be at least 8 characters long')
        if len(v.encode('utf-8')) > 72:
            raise ValueError('Password is too long (max 72 bytes)')
        return v


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class User(UserBase):
    id: int
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str


class TokenData(BaseModel):
    email: Optional[str] = None


# ============================================================================
# Platform Schemas
# ============================================================================

class PlatformType(str, Enum):
    TWITTER = "twitter"
    FACEBOOK = "facebook"
    INSTAGRAM = "instagram"
    LINKEDIN = "linkedin"
    GOOGLE_FIT = "google_fit"
    FITBIT = "fitbit"
    GOOGLE_DRIVE = "google_drive"
    DROPBOX = "dropbox"
    PLAID_BANKING = "plaid_banking"


class PlatformConnection(BaseModel):
    id: int
    platform_name: str
    platform_username: Optional[str]
    is_active: bool
    connected_at: datetime
    last_synced_at: Optional[datetime]
    
    class Config:
        from_attributes = True


class PlatformConnectionCreate(BaseModel):
    platform_name: str
    access_token: str
    refresh_token: Optional[str] = None


# ============================================================================
# Data Schemas
# ============================================================================

class RawDataBase(BaseModel):
    data_type: str
    raw_content: Dict[str, Any]


class RawData(RawDataBase):
    id: int
    user_id: int
    platform_id: int
    fetched_at: datetime
    
    class Config:
        from_attributes = True


class NormalizedDataBase(BaseModel):
    data_category: str
    normalized_content: Dict[str, Any]
    source_platform: Optional[str] = None


class NormalizedData(NormalizedDataBase):
    id: int
    user_id: int
    created_at: datetime
    
    class Config:
        from_attributes = True


# ============================================================================
# Export Schemas
# ============================================================================

class DataExportCreate(BaseModel):
    export_format: str  # json, csv, xlsx
    platforms: Optional[List[str]] = None
    date_range: Optional[Dict[str, str]] = None


class DataExport(BaseModel):
    id: int
    user_id: int
    export_format: str
    file_path: str
    file_size_bytes: Optional[int]
    export_status: str
    created_at: datetime
    
    class Config:
        from_attributes = True


# ============================================================================
# Insights Schemas
# ============================================================================

class DataInsight(BaseModel):
    insight_type: str
    title: str
    description: str
    data: Dict[str, Any]
    confidence_score: Optional[int] = None


class ChartData(BaseModel):
    chart_type: str
    title: str
    labels: List[str]
    datasets: List[Dict[str, Any]]


class SummaryStats(BaseModel):
    total_posts: int
    total_activities: int
    total_transactions: int
    total_files: int
    date_range: Dict[str, str]
