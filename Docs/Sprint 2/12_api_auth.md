# Authentication API (auth.py)

## File: `backend/app/api/v1/endpoints/auth.py`

## Purpose
This module defines FastAPI endpoints for user authentication including registration, login, token refresh, and password management.

---

## Complete Code

```python
"""
Authentication API Endpoints
"""

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from datetime import timedelta

from app.db.session import get_db
from app.schemas.user import Token, LoginRequest, UserCreate, UserResponse, PasswordChange
from app.services.user_service import UserService
from app.core.security import (
    create_access_token, 
    create_refresh_token,
    get_current_user,
    decode_token
)
from app.core.config import settings
from app.models.user import User

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(
    user_data: UserCreate,
    db: Session = Depends(get_db)
):
    """
    Register a new user account.
    
    - **email**: Unique email address
    - **password**: Minimum 8 characters
    - **first_name**: User's first name
    - **last_name**: User's last name
    - **user_type**: employee, client, agent, or admin
    """
    service = UserService(db)
    
    try:
        user = service.create_user(user_data)
        return user
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post("/login", response_model=Token)
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    """
    Login with email and password to get JWT tokens.
    
    Returns access_token and refresh_token.
    """
    service = UserService(db)
    
    user = service.authenticate(form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Create tokens
    access_token = create_access_token(data={"sub": user.id})
    refresh_token = create_refresh_token(data={"sub": user.id})
    
    return Token(
        access_token=access_token,
        refresh_token=refresh_token,
        token_type="bearer"
    )


@router.post("/login/json", response_model=Token)
async def login_json(
    login_data: LoginRequest,
    db: Session = Depends(get_db)
):
    """
    Login with JSON body (alternative to form-based login).
    """
    service = UserService(db)
    
    user = service.authenticate(login_data.email, login_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password"
        )
    
    access_token = create_access_token(data={"sub": user.id})
    refresh_token = create_refresh_token(data={"sub": user.id})
    
    return Token(
        access_token=access_token,
        refresh_token=refresh_token,
        token_type="bearer"
    )


@router.post("/refresh", response_model=Token)
async def refresh_token(
    refresh_token: str,
    db: Session = Depends(get_db)
):
    """
    Get new access token using refresh token.
    """
    payload = decode_token(refresh_token)
    if not payload or payload.get("type") != "refresh":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token"
        )
    
    user_id = payload.get("sub")
    service = UserService(db)
    user = service.get_by_id(user_id)
    
    if not user or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found or inactive"
        )
    
    new_access_token = create_access_token(data={"sub": user.id})
    new_refresh_token = create_refresh_token(data={"sub": user.id})
    
    return Token(
        access_token=new_access_token,
        refresh_token=new_refresh_token,
        token_type="bearer"
    )


@router.get("/me", response_model=UserResponse)
async def get_current_user_info(
    current_user: User = Depends(get_current_user)
):
    """
    Get current authenticated user's information.
    """
    return current_user


@router.post("/change-password")
async def change_password(
    password_data: PasswordChange,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Change current user's password.
    """
    service = UserService(db)
    
    success = service.change_password(
        current_user.id,
        password_data.current_password,
        password_data.new_password
    )
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Current password is incorrect"
        )
    
    return {"message": "Password changed successfully"}
```

---

## Line-by-Line Explanation

### Imports Section

```python
from fastapi import APIRouter, Depends, HTTPException, status
```
- **APIRouter**: Create grouped endpoints
- **Depends**: Dependency injection
- **HTTPException**: Raise HTTP errors
- **status**: HTTP status codes (201, 400, 401, etc.)

```python
from fastapi.security import OAuth2PasswordRequestForm
```
- **OAuth2PasswordRequestForm**: Standard OAuth2 login form
- **Fields**: username, password
- **Swagger UI**: Auto-generates login form

```python
from app.db.session import get_db
from app.schemas.user import Token, LoginRequest, UserCreate, UserResponse, PasswordChange
from app.services.user_service import UserService
from app.core.security import (
    create_access_token, 
    create_refresh_token,
    get_current_user,
    decode_token
)
```
- **get_db**: Database session dependency
- **Schemas**: Request/response validation
- **UserService**: Business logic
- **Security functions**: Token management

---

### Router Setup

```python
router = APIRouter(prefix="/auth", tags=["Authentication"])
```
- **APIRouter()**: Create router for grouping endpoints
- **prefix="/auth"**: All routes start with /auth
- **tags**: Group in Swagger UI docs
- **Final URL**: `/api/v1/auth/...`

---

### Register Endpoint

```python
@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(
    user_data: UserCreate,
    db: Session = Depends(get_db)
):
```
- **`@router.post`**: HTTP POST method
- **`"/register"`**: Endpoint path → `/api/v1/auth/register`
- **`response_model=UserResponse`**: Auto-serialize response
- **`status_code=201`**: Created status
- **`user_data: UserCreate`**: Validated request body
- **`db: Session = Depends(get_db)`**: Injected database session

```python
    """
    Register a new user account.
    
    - **email**: Unique email address
    - **password**: Minimum 8 characters
    - **first_name**: User's first name
    - **last_name**: User's last name
    - **user_type**: employee, client, agent, or admin
    """
```
- **Docstring**: Shows in Swagger UI
- **Markdown**: Formatted parameter descriptions

```python
    service = UserService(db)
    
    try:
        user = service.create_user(user_data)
        return user
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
```
- **Create service**: Pass database session
- **Call create_user**: Business logic
- **Catch ValueError**: "Email already registered"
- **400 Bad Request**: Validation error response

---

### Login Endpoint (Form)

```python
@router.post("/login", response_model=Token)
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
```
- **`OAuth2PasswordRequestForm`**: Standard OAuth2 form
- **Swagger UI**: Generates username/password form
- **Note**: `username` field used for email

```python
    user = service.authenticate(form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
```
- **Authenticate**: Check credentials
- **If fails**: 401 Unauthorized
- **WWW-Authenticate header**: OAuth2 standard

```python
    access_token = create_access_token(data={"sub": user.id})
    refresh_token = create_refresh_token(data={"sub": user.id})
    
    return Token(
        access_token=access_token,
        refresh_token=refresh_token,
        token_type="bearer"
    )
```
- **Create tokens**: Short-lived access, long-lived refresh
- **`"sub": user.id`**: Standard JWT claim for subject
- **Return Token**: Pydantic model auto-serialized

---

### Login Endpoint (JSON)

```python
@router.post("/login/json", response_model=Token)
async def login_json(
    login_data: LoginRequest,
    db: Session = Depends(get_db)
):
```
- **Alternative**: JSON body instead of form
- **LoginRequest**: `{"email": "...", "password": "..."}`
- **RESTful**: Prefer JSON over form data

---

### Token Refresh Endpoint

```python
@router.post("/refresh", response_model=Token)
async def refresh_token(
    refresh_token: str,
    db: Session = Depends(get_db)
):
    """
    Get new access token using refresh token.
    """
    payload = decode_token(refresh_token)
    if not payload or payload.get("type") != "refresh":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token"
        )
```
- **Decode token**: Verify signature and expiration
- **Check type**: Must be refresh token, not access
- **Security**: Prevent access token reuse

```python
    user_id = payload.get("sub")
    service = UserService(db)
    user = service.get_by_id(user_id)
    
    if not user or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found or inactive"
        )
```
- **Get user**: Verify still exists
- **Check active**: Account not deactivated
- **Security**: Revoke tokens for deleted users

```python
    new_access_token = create_access_token(data={"sub": user.id})
    new_refresh_token = create_refresh_token(data={"sub": user.id})
```
- **Issue new tokens**: Both refreshed
- **Token rotation**: New refresh token each time

---

### Get Current User Endpoint

```python
@router.get("/me", response_model=UserResponse)
async def get_current_user_info(
    current_user: User = Depends(get_current_user)
):
    """
    Get current authenticated user's information.
    """
    return current_user
```
- **Protected endpoint**: Requires authentication
- **`get_current_user`**: Validates token, returns User
- **Response**: User info (excluding password)

---

### Change Password Endpoint

```python
@router.post("/change-password")
async def change_password(
    password_data: PasswordChange,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
```
- **Protected**: Must be logged in
- **PasswordChange**: current + new password
- **Security**: Verify current password

```python
    success = service.change_password(
        current_user.id,
        password_data.current_password,
        password_data.new_password
    )
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Current password is incorrect"
        )
    
    return {"message": "Password changed successfully"}
```
- **Verify current**: Prevent unauthorized changes
- **Return message**: Confirmation

---

## API Examples

### Register
```http
POST /api/v1/auth/register
Content-Type: application/json

{
  "email": "john@example.com",
  "password": "securepass123",
  "first_name": "John",
  "last_name": "Doe",
  "user_type": "employee"
}

Response (201 Created):
{
  "id": "550e8400-...",
  "email": "john@example.com",
  "first_name": "John",
  "last_name": "Doe",
  "user_type": "employee",
  "is_active": true,
  "created_at": "2026-01-30T10:00:00Z"
}
```

### Login
```http
POST /api/v1/auth/login
Content-Type: application/x-www-form-urlencoded

username=john@example.com&password=securepass123

Response (200 OK):
{
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIs...",
  "token_type": "bearer"
}
```

### Protected Request
```http
GET /api/v1/auth/me
Authorization: Bearer eyJhbGciOiJIUzI1NiIs...

Response (200 OK):
{
  "id": "550e8400-...",
  "email": "john@example.com",
  "first_name": "John",
  "last_name": "Doe",
  ...
}
```
