# Configuration Module (config.py)

## File: `backend/app/core/config.py`

## Purpose
This module handles all application configuration settings using Pydantic's BaseSettings. It loads configuration from environment variables and provides type-safe access to settings throughout the application.

---

## Complete Code

```python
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
```

---

## Line-by-Line Explanation

### Imports Section

```python
from pydantic_settings import BaseSettings
```
- **Purpose**: Import `BaseSettings` from pydantic_settings package
- **What it does**: BaseSettings is a special Pydantic class that automatically reads values from environment variables
- **Why we use it**: Provides type-safe configuration with automatic validation and environment variable support

```python
from typing import Optional
```
- **Purpose**: Import Optional type hint from Python's typing module
- **What it does**: Allows us to define optional fields that can be None
- **Why we use it**: Type hints improve code readability and IDE support

```python
from functools import lru_cache
```
- **Purpose**: Import Least Recently Used (LRU) cache decorator
- **What it does**: Caches function return values so the function runs only once
- **Why we use it**: Ensures Settings object is created only once (singleton pattern)

---

### Settings Class Definition

```python
class Settings(BaseSettings):
    """Application Settings"""
```
- **Purpose**: Define the main Settings class inheriting from BaseSettings
- **What it does**: Creates a configuration class that reads from environment variables
- **Why we use it**: Centralized configuration management with validation

---

### Application Information Settings

```python
    APP_NAME: str = "AI Support Ticket System"
```
- **Purpose**: Define the application name
- **Type**: String
- **Default Value**: "AI Support Ticket System"
- **Usage**: Displayed in API documentation and logs

```python
    APP_VERSION: str = "1.0.0"
```
- **Purpose**: Define the application version
- **Type**: String
- **Default Value**: "1.0.0"
- **Usage**: Semantic versioning for API version tracking

```python
    DEBUG: bool = True
```
- **Purpose**: Enable/disable debug mode
- **Type**: Boolean
- **Default Value**: True (should be False in production)
- **Usage**: Controls verbose logging and error details

---

### Database Configuration

```python
    DATABASE_URL: str = "mysql+pymysql://support_user:support_password@localhost:3306/support_ticket_db"
```
- **Purpose**: MySQL database connection string
- **Format**: `dialect+driver://username:password@host:port/database`
- **Components**:
  - `mysql+pymysql`: MySQL database with PyMySQL driver
  - `support_user:support_password`: Username and password
  - `localhost:3306`: Host and port
  - `support_ticket_db`: Database name
- **Usage**: SQLAlchemy uses this to connect to MySQL

---

### Redis Configuration

```python
    REDIS_URL: str = "redis://localhost:6379/0"
```
- **Purpose**: Redis server connection string
- **Format**: `redis://host:port/database_number`
- **Components**:
  - `localhost:6379`: Redis server address
  - `/0`: Database number (Redis has 16 databases: 0-15)
- **Usage**: Caching, session storage, real-time features

---

### ChromaDB Configuration

```python
    CHROMADB_HOST: str = "localhost"
    CHROMADB_PORT: int = 8000
```
- **Purpose**: ChromaDB vector database connection settings
- **CHROMADB_HOST**: Server hostname
- **CHROMADB_PORT**: Server port number
- **Usage**: Semantic search for FAQs and knowledge base

---

### JWT Authentication Settings

```python
    SECRET_KEY: str = "your-super-secret-key-change-in-production"
```
- **Purpose**: Secret key for signing JWT tokens
- **Security Note**: MUST be changed in production to a random, secure string
- **How to generate**: `openssl rand -hex 32`
- **Usage**: Cryptographically sign tokens to prevent tampering

```python
    ALGORITHM: str = "HS256"
```
- **Purpose**: JWT signing algorithm
- **Value**: HS256 (HMAC with SHA-256)
- **Why HS256**: Fast, secure for server-side token validation
- **Alternative**: RS256 for asymmetric encryption

```python
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
```
- **Purpose**: Access token expiration time
- **Value**: 30 minutes
- **Why short**: Security - limits damage if token is stolen
- **Usage**: User must refresh token after 30 minutes

```python
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
```
- **Purpose**: Refresh token expiration time
- **Value**: 7 days
- **Why longer**: Convenience - user doesn't need to login frequently
- **Usage**: Used to get new access tokens without re-authentication

---

### CORS Configuration

```python
    CORS_ORIGINS: list[str] = ["http://localhost:3000", "http://localhost:5173"]
```
- **Purpose**: Allowed origins for Cross-Origin Resource Sharing
- **Values**: 
  - `http://localhost:3000`: React default port
  - `http://localhost:5173`: Vite default port
- **What CORS does**: Controls which domains can make API requests
- **Security**: Prevents unauthorized websites from accessing your API

---

### AI Model Settings

```python
    EMBEDDING_MODEL: str = "all-MiniLM-L6-v2"
```
- **Purpose**: Sentence transformer model for generating embeddings
- **Model**: all-MiniLM-L6-v2 (lightweight, fast, accurate)
- **Usage**: Convert text to numerical vectors for semantic search

```python
    EMBEDDING_DIMENSION: int = 384
```
- **Purpose**: Vector dimension size
- **Value**: 384 (fixed by the model)
- **Usage**: ChromaDB needs to know vector size for storage

---

### SLA Settings

```python
    SLA_HIGH_PRIORITY: int = 2    # 2 hours
    SLA_MEDIUM_PRIORITY: int = 24  # 24 hours (1 day)
    SLA_LOW_PRIORITY: int = 48     # 48 hours (2 days)
```
- **Purpose**: Service Level Agreement deadlines by priority
- **Units**: Hours
- **Usage**: Calculate ticket SLA deadline when ticket is created
- **Business Rule**: High priority = respond within 2 hours

---

### File Upload Settings

```python
    MAX_UPLOAD_SIZE_MB: int = 10
```
- **Purpose**: Maximum file upload size
- **Value**: 10 megabytes
- **Usage**: Validate file size before accepting upload

```python
    ALLOWED_FILE_TYPES: list[str] = ["pdf", "docx", "txt", "png", "jpg", "jpeg"]
```
- **Purpose**: Allowed file extensions for uploads
- **Values**: Common document and image formats
- **Security**: Prevents upload of executable or dangerous files

---

### Config Inner Class

```python
    class Config:
        env_file = ".env"
        case_sensitive = True
```
- **Purpose**: Pydantic configuration options
- **env_file = ".env"**: Load from .env file in project root
- **case_sensitive = True**: Environment variables are case-sensitive
- **Usage**: Pydantic reads UPPERCASE environment variables

---

### Cached Settings Function

```python
@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance"""
    return Settings()
```
- **@lru_cache()**: Decorator that caches the return value
- **Purpose**: Create settings only once (singleton pattern)
- **Why cache**: Reading .env file is expensive, do it once
- **Return type**: Settings object

---

### Global Settings Instance

```python
settings = get_settings()
```
- **Purpose**: Create global settings instance at module load
- **Usage**: Import and use: `from app.core.config import settings`
- **Example**: `print(settings.APP_NAME)`

---

## Usage Examples

### Accessing Settings

```python
from app.core.config import settings

# Access any setting
print(settings.APP_NAME)           # "AI Support Ticket System"
print(settings.DATABASE_URL)       # MySQL connection string
print(settings.SECRET_KEY)         # JWT secret key
print(settings.SLA_HIGH_PRIORITY)  # 2 (hours)
```

### In Other Modules

```python
from app.core.config import settings

# Database connection
engine = create_engine(settings.DATABASE_URL)

# JWT token creation
token = jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)

# SLA calculation
from datetime import timedelta
sla_deadline = datetime.utcnow() + timedelta(hours=settings.SLA_HIGH_PRIORITY)
```

---

## Environment Variable Override

Any setting can be overridden by setting an environment variable:

```bash
# .env file
APP_NAME="My Custom Support System"
DEBUG=false
DATABASE_URL=mysql+pymysql://prod_user:prod_pass@db.example.com:3306/prod_db
SECRET_KEY=your-super-secret-production-key-here
```

The environment variable takes precedence over the default value in the code.
