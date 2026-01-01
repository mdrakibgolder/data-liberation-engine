from sqlalchemy import Column, Integer, String, DateTime, Text, ForeignKey, Boolean, JSON
from sqlalchemy.orm import relationship, Mapped, mapped_column
from datetime import datetime
from passlib.context import CryptContext
from database import Base

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto", bcrypt__max_rounds=12)


class User(Base):
    __tablename__ = "users"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    full_name = Column(String, nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    platform_connections = relationship("PlatformConnection", back_populates="user", cascade="all, delete-orphan")
    raw_data = relationship("RawData", back_populates="user", cascade="all, delete-orphan")
    normalized_data = relationship("NormalizedData", back_populates="user", cascade="all, delete-orphan")
    
    @staticmethod
    def verify_password(plain_password, hashed_password):
        return pwd_context.verify(plain_password, hashed_password)
    
    @staticmethod
    def get_password_hash(password):
        # Ensure password is a string and within bcrypt's 72-byte limit
        if isinstance(password, bytes):
            password = password.decode('utf-8')
        return pwd_context.hash(password[:72])
    
    @classmethod
    def create_user(cls, db, email: str, password: str, full_name: str = ""):
        hashed_password = cls.get_password_hash(password)
        db_user = cls(
            email=email,
            hashed_password=hashed_password,
            full_name=full_name
        )
        db.add(db_user)
        db.commit()
        db.refresh(db_user)
        return db_user


class PlatformConnection(Base):
    __tablename__ = "platform_connections"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    platform_name = Column(String, nullable=False)  # twitter, facebook, google_fit, etc.
    access_token = Column(Text, nullable=False)  # Encrypted in production
    refresh_token = Column(Text, nullable=True)
    token_expires_at = Column(DateTime, nullable=True)
    platform_user_id = Column(String, nullable=True)
    platform_username = Column(String, nullable=True)
    is_active = Column(Boolean, default=True)
    connected_at = Column(DateTime, default=datetime.utcnow)
    last_synced_at = Column(DateTime, nullable=True)
    
    # Relationships
    user = relationship("User", back_populates="platform_connections")
    raw_data = relationship("RawData", back_populates="platform", cascade="all, delete-orphan")


class RawData(Base):
    __tablename__ = "raw_data"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    platform_id = Column(Integer, ForeignKey("platform_connections.id"), nullable=False)
    data_type = Column(String, nullable=False)  # posts, activities, transactions, files, etc.
    raw_content = Column(JSON, nullable=False)  # Store as JSON
    fetched_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="raw_data")
    platform = relationship("PlatformConnection", back_populates="raw_data")


class NormalizedData(Base):
    __tablename__ = "normalized_data"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    data_category = Column(String, nullable=False)  # social_post, fitness_activity, transaction, file
    normalized_content = Column(JSON, nullable=False)
    source_platform = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="normalized_data")


class DataExport(Base):
    __tablename__ = "data_exports"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    export_format = Column(String, nullable=False)  # json, csv, xlsx
    file_path = Column(String, nullable=False)
    file_size_bytes = Column(Integer, nullable=True)
    export_status = Column(String, default="completed")  # pending, completed, failed
    created_at = Column(DateTime, default=datetime.utcnow)


class AIInsight(Base):
    __tablename__ = "ai_insights"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    insight_type = Column(String, nullable=False)  # pattern, recommendation, summary
    insight_content = Column(JSON, nullable=False)
    confidence_score = Column(Integer, nullable=True)  # 0-100
    generated_at = Column(DateTime, default=datetime.utcnow)
