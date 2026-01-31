# Main Application (main.py)

## File: `backend/app/main.py`

## Purpose
This is the main FastAPI application file that creates the app instance, configures middleware, exception handlers, and includes all API routes.

---

## Complete Code

```python
"""
AI-Powered Support Ticket System - Main Application
FastAPI Backend with MySQL, ChromaDB, and Redis
"""

from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from contextlib import asynccontextmanager
import logging

from app.core.config import settings
from app.api.v1.router import api_router
from app.db.session import engine, init_db
from app.db.base import Base

# Configure logging
logging.basicConfig(
    level=logging.INFO if settings.DEBUG else logging.WARNING,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan handler.
    Runs startup and shutdown code.
    """
    # Startup
    logger.info("🚀 Starting AI Support Ticket System...")
    
    # Create database tables if they don't exist
    try:
        Base.metadata.create_all(bind=engine)
        logger.info("✅ Database tables verified")
    except Exception as e:
        logger.error(f"❌ Database connection error: {e}")
    
    # TODO: Initialize ChromaDB collections
    # TODO: Initialize Redis connection
    
    logger.info(f"✅ Application started successfully on port 8080")
    logger.info(f"📚 API Documentation: http://localhost:8080/docs")
    
    yield
    
    # Shutdown
    logger.info("👋 Shutting down application...")


# Create FastAPI application
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="""
    ## AI-Powered Intelligent Support Ticket System
    
    This API provides endpoints for:
    
    - **Authentication**: User registration, login, JWT token management
    - **Users**: User and agent management
    - **Tickets**: Support ticket CRUD operations
    - **Messages**: Real-time chat within tickets
    - **Knowledge Base**: FAQ and document search (coming in Sprint 3)
    - **AI Agents**: Ticket classification, prioritization, and routing (coming in Sprint 3)
    
    ### Authentication
    
    All endpoints (except registration and login) require a valid JWT token.
    Include the token in the Authorization header:
    
    ```
    Authorization: Bearer <your_access_token>
    ```
    """,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Exception handlers
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Handle validation errors with clear messages"""
    errors = []
    for error in exc.errors():
        errors.append({
            "field": ".".join(str(loc) for loc in error["loc"]),
            "message": error["msg"],
            "type": error["type"]
        })
    
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={"detail": "Validation error", "errors": errors}
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """Handle unexpected errors"""
    logger.error(f"Unexpected error: {exc}", exc_info=True)
    
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "An unexpected error occurred. Please try again later."}
    )


# Include API router
app.include_router(api_router)


# Health check endpoint
@app.get("/health", tags=["Health"])
async def health_check():
    """
    Health check endpoint.
    Returns the status of the application and its dependencies.
    """
    return {
        "status": "healthy",
        "version": settings.APP_VERSION,
        "service": settings.APP_NAME
    }


@app.get("/", tags=["Root"])
async def root():
    """
    Root endpoint - API information
    """
    return {
        "message": "Welcome to AI Support Ticket System API",
        "version": settings.APP_VERSION,
        "docs": "/docs",
        "health": "/health"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8080,
        reload=settings.DEBUG
    )
```

---

## Line-by-Line Explanation

### Imports Section

```python
from fastapi import FastAPI, Request, status
```
- **FastAPI**: Main application class
- **Request**: HTTP request object
- **status**: HTTP status code constants

```python
from fastapi.middleware.cors import CORSMiddleware
```
- **CORSMiddleware**: Handle Cross-Origin Resource Sharing
- **Allows**: Frontend on different domain to call API

```python
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
```
- **JSONResponse**: Return JSON response manually
- **RequestValidationError**: Pydantic validation errors

```python
from contextlib import asynccontextmanager
```
- **asynccontextmanager**: Create async context manager
- **Usage**: Lifespan events (startup/shutdown)

```python
import logging
```
- **logging**: Python standard logging
- **Usage**: Application logs

---

### Logging Configuration

```python
logging.basicConfig(
    level=logging.INFO if settings.DEBUG else logging.WARNING,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)
```
- **level**: INFO in debug, WARNING in production
- **format**: Timestamp + module + level + message
- **logger**: Module-specific logger

---

### Lifespan Handler

```python
@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan handler.
    Runs startup and shutdown code.
    """
```
- **Purpose**: Run code on startup and shutdown
- **Pattern**: Replaces deprecated `@app.on_event`
- **async**: Allows async operations

```python
    # Startup
    logger.info("🚀 Starting AI Support Ticket System...")
    
    try:
        Base.metadata.create_all(bind=engine)
        logger.info("✅ Database tables verified")
    except Exception as e:
        logger.error(f"❌ Database connection error: {e}")
```
- **create_all()**: Create tables if not exist
- **Error handling**: Log but don't crash
- **Idempotent**: Safe to call multiple times

```python
    yield
```
- **yield**: Pause here while app runs
- **Context manager**: Code before yield = startup, after = shutdown

```python
    # Shutdown
    logger.info("👋 Shutting down application...")
```
- **Cleanup**: Close connections, flush logs
- **Graceful**: Runs on CTRL+C or shutdown signal

---

### FastAPI Application

```python
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
```
- **title**: Shows in Swagger UI header
- **version**: API version (semantic versioning)

```python
    description="""
    ## AI-Powered Intelligent Support Ticket System
    
    This API provides endpoints for:
    
    - **Authentication**: User registration, login, JWT token management
    ...
    """,
```
- **description**: Markdown for Swagger UI
- **Formatted**: Headers, lists, code blocks
- **Documentation**: Explains API usage

```python
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan
)
```
- **docs_url**: Swagger UI location
- **redoc_url**: Alternative docs UI
- **openapi_url**: OpenAPI spec JSON
- **lifespan**: Our startup/shutdown handler

---

### CORS Middleware

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```
- **add_middleware()**: Add middleware to pipeline
- **allow_origins**: Which domains can call API
- **allow_credentials**: Allow cookies/auth
- **allow_methods**: All HTTP methods (GET, POST, etc.)
- **allow_headers**: All headers (Authorization, Content-Type)

**Without CORS:** Browser blocks requests from frontend to API if different origin.

---

### Exception Handlers

```python
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Handle validation errors with clear messages"""
    errors = []
    for error in exc.errors():
        errors.append({
            "field": ".".join(str(loc) for loc in error["loc"]),
            "message": error["msg"],
            "type": error["type"]
        })
    
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={"detail": "Validation error", "errors": errors}
    )
```
- **Purpose**: Format Pydantic validation errors
- **Custom format**: More readable than default
- **Example response**:
```json
{
  "detail": "Validation error",
  "errors": [
    {"field": "body.email", "message": "invalid email format", "type": "value_error"}
  ]
}
```

```python
@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """Handle unexpected errors"""
    logger.error(f"Unexpected error: {exc}", exc_info=True)
    
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "An unexpected error occurred. Please try again later."}
    )
```
- **Catch-all**: Handle any unhandled exception
- **Log full error**: With stack trace (`exc_info=True`)
- **User-friendly**: Don't expose internal details
- **Security**: Hide sensitive error info

---

### Include Router

```python
app.include_router(api_router)
```
- **Purpose**: Add all API routes
- **api_router**: Combined router from all endpoints
- **Routes added**: `/api/v1/auth/...`, `/api/v1/users/...`, etc.

---

### Health Check

```python
@app.get("/health", tags=["Health"])
async def health_check():
    """
    Health check endpoint.
    Returns the status of the application and its dependencies.
    """
    return {
        "status": "healthy",
        "version": settings.APP_VERSION,
        "service": settings.APP_NAME
    }
```
- **Purpose**: Check if app is running
- **Used by**: Load balancers, Kubernetes, monitoring
- **Simple**: Returns quickly, minimal work
- **Future**: Add DB/Redis health checks

---

### Root Endpoint

```python
@app.get("/", tags=["Root"])
async def root():
    """
    Root endpoint - API information
    """
    return {
        "message": "Welcome to AI Support Ticket System API",
        "version": settings.APP_VERSION,
        "docs": "/docs",
        "health": "/health"
    }
```
- **Purpose**: API welcome page
- **Helpful**: Points to docs and health
- **Discovery**: First thing users see

---

### Main Entry Point

```python
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8080,
        reload=settings.DEBUG
    )
```
- **`if __name__ == "__main__"`**: Run when executed directly
- **uvicorn.run()**: Start ASGI server
- **host="0.0.0.0"**: Accept connections from any IP
- **port=8080**: Server port
- **reload=DEBUG**: Auto-restart on file changes (dev only)

**Usage:**
```bash
python -m app.main
# or
uvicorn app.main:app --reload --port 8080
```

---

## Request Flow

```
Client Request
      │
      ▼
  CORS Middleware
      │
      ▼
  Exception Handlers
      │
      ▼
  API Router (/api/v1/...)
      │
      ├── Auth Endpoints
      ├── User Endpoints
      └── Ticket Endpoints
      │
      ▼
  Response to Client
```

---

## Swagger UI

Access at: http://localhost:8080/docs

Features:
- Interactive API testing
- Request/response examples
- Authentication support (Authorize button)
- Schema documentation
