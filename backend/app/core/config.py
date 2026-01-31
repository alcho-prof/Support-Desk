"""
AI-Powered Support Ticket System - Configuration
All application settings loaded from environment variables
"""

from pydantic_settings import BaseSettings
from typing import Optional
from functools import lru_cache


class Settings(BaseSettings):
    """Application Settings"""
    
    # App Info
    APP_NAME: str = "AI Support Ticket System"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    
    # Database - MySQL
    DATABASE_URL: str = "mysql+pymysql://support_user:support_password@localhost:3306/support_ticket_db"
    
    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"
    
    # ChromaDB
    CHROMADB_HOST: str = "localhost"
    CHROMADB_PORT: int = 8000
    
    # JWT Authentication
    SECRET_KEY: str = "your-super-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    
    # CORS
    CORS_ORIGINS: list[str] = ["http://localhost:3000", "http://localhost:5173"]
    
    # AI Model Settings
    EMBEDDING_MODEL: str = "all-MiniLM-L6-v2"
    EMBEDDING_DIMENSION: int = 384
    
    # SLA Settings (in hours)
    SLA_HIGH_PRIORITY: int = 2
    SLA_MEDIUM_PRIORITY: int = 24
    SLA_LOW_PRIORITY: int = 48
    
    # File Upload
    MAX_UPLOAD_SIZE_MB: int = 10
    ALLOWED_FILE_TYPES: list[str] = ["pdf", "docx", "txt", "png", "jpg", "jpeg"]
    
    class Config:
        env_file = ".env"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance"""
    return Settings()


settings = get_settings()
