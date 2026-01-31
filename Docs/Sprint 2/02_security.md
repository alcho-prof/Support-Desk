# Security Module (security.py)

## File: `backend/app/core/security.py`

## Purpose
This module handles all security-related functionality including password hashing, JWT token creation/validation, and authentication dependencies for FastAPI endpoints.

---

## Complete Code

```python
"""
Security utilities - Password hashing, JWT tokens, and authentication
"""

from datetime import datetime, timedelta
from typing import Optional, Union
from jose import JWTError, jwt
from passlib.context import CryptContext
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.core.config import settings
from app.db.session import get_db
from app.models.user import User

# Password hashing context
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# OAuth2 scheme for token authentication
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against its hash"""
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """Generate password hash"""
    return pwd_context.hash(password)


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """Create JWT access token"""
    to_encode = data.copy()
    
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    
    to_encode.update({"exp": expire, "type": "access"})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    
    return encoded_jwt


def create_refresh_token(data: dict) -> str:
    """Create JWT refresh token"""
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    to_encode.update({"exp": expire, "type": "refresh"})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    
    return encoded_jwt


def decode_token(token: str) -> Optional[dict]:
    """Decode and validate JWT token"""
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        return payload
    except JWTError:
        return None


async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
) -> User:
    """Get current authenticated user from JWT token"""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    payload = decode_token(token)
    if payload is None:
        raise credentials_exception
    
    user_id: str = payload.get("sub")
    if user_id is None:
        raise credentials_exception
    
    user = db.query(User).filter(User.id == user_id).first()
    if user is None:
        raise credentials_exception
    
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is inactive"
        )
    
    return user


async def get_current_active_user(
    current_user: User = Depends(get_current_user)
) -> User:
    """Ensure user is active"""
    if not current_user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Inactive user"
        )
    return current_user


def require_roles(*allowed_roles: str):
    """Dependency to require specific user roles"""
    async def role_checker(current_user: User = Depends(get_current_user)) -> User:
        if current_user.user_type not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Access denied. Required roles: {', '.join(allowed_roles)}"
            )
        return current_user
    return role_checker


# Shortcuts for common role requirements
require_admin = require_roles("admin")
require_agent = require_roles("admin", "agent")
require_customer = require_roles("admin", "agent", "employee", "client")
```

---

## Line-by-Line Explanation

### Imports Section

```python
from datetime import datetime, timedelta
```
- **datetime**: Get current time for token expiration
- **timedelta**: Calculate time differences (e.g., expire in 30 minutes)
- **Usage**: Set token expiration times

```python
from typing import Optional, Union
```
- **Optional**: Type hint for values that can be None
- **Union**: Type hint for multiple possible types
- **Usage**: Function parameter and return type hints

```python
from jose import JWTError, jwt
```
- **jwt**: Create and decode JSON Web Tokens
- **JWTError**: Exception raised for invalid tokens
- **Library**: python-jose (JavaScript Object Signing and Encryption)

```python
from passlib.context import CryptContext
```
- **CryptContext**: Password hashing utility
- **Library**: passlib
- **Usage**: Securely hash and verify passwords

```python
from fastapi import Depends, HTTPException, status
```
- **Depends**: FastAPI dependency injection system
- **HTTPException**: Raise HTTP errors
- **status**: HTTP status code constants (401, 403, etc.)

```python
from fastapi.security import OAuth2PasswordBearer
```
- **OAuth2PasswordBearer**: OAuth2 authentication scheme
- **What it does**: Extracts Bearer token from Authorization header
- **Usage**: `Authorization: Bearer <token>`

```python
from sqlalchemy.orm import Session
```
- **Session**: SQLAlchemy database session type
- **Usage**: Type hint for database session parameter

```python
from app.core.config import settings
from app.db.session import get_db
from app.models.user import User
```
- **settings**: Application configuration
- **get_db**: Database session dependency
- **User**: User model for database queries

---

### Password Hashing Configuration

```python
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
```
- **CryptContext**: Create password hashing context
- **schemes=["bcrypt"]**: Use bcrypt algorithm for hashing
- **deprecated="auto"**: Automatically handle deprecated hash formats
- **Why bcrypt**: 
  - Slow by design (prevents brute force)
  - Includes salt automatically
  - Industry standard for password hashing

---

### OAuth2 Configuration

```python
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")
```
- **OAuth2PasswordBearer**: Create OAuth2 scheme
- **tokenUrl**: URL where users get tokens (login endpoint)
- **What it does**:
  1. Looks for `Authorization: Bearer <token>` header
  2. Extracts the token
  3. Returns the token string for validation
- **Swagger UI**: Generates "Authorize" button in docs

---

### Password Functions

```python
def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against its hash"""
    return pwd_context.verify(plain_password, hashed_password)
```
- **Purpose**: Check if a password matches its hash
- **Parameters**:
  - `plain_password`: Password user entered
  - `hashed_password`: Hash stored in database
- **Returns**: True if passwords match, False otherwise
- **How it works**: Bcrypt extracts salt from hash, re-hashes plain password, compares

```python
def get_password_hash(password: str) -> str:
    """Generate password hash"""
    return pwd_context.hash(password)
```
- **Purpose**: Hash a plain text password for storage
- **Parameter**: Plain text password
- **Returns**: Bcrypt hash string (includes salt)
- **Example output**: `$2b$12$LQv3c1yqBWVHxkd0LHAkCO...`
- **Format**: `$2b$<cost>$<22-char-salt><31-char-hash>`

---

### Access Token Creation

```python
def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """Create JWT access token"""
    to_encode = data.copy()
```
- **Purpose**: Generate JWT access token for authentication
- **Parameters**:
  - `data`: Payload data (usually contains user ID)
  - `expires_delta`: Optional custom expiration time
- **`data.copy()`**: Create copy to avoid modifying original

```python
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
```
- **Logic**: Use custom expiration or default (30 minutes)
- **`datetime.utcnow()`**: Current time in UTC (important for consistency)
- **Why UTC**: Avoids timezone issues across servers

```python
    to_encode.update({"exp": expire, "type": "access"})
```
- **`exp`**: Standard JWT claim for expiration time
- **`type`**: Custom claim to distinguish access vs refresh tokens
- **JWT validates**: Automatically rejects expired tokens

```python
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt
```
- **`jwt.encode()`**: Create signed JWT string
- **Parameters**:
  - Payload dictionary
  - Secret key for signing
  - Algorithm (HS256)
- **Output**: Three-part token: `header.payload.signature`

---

### Refresh Token Creation

```python
def create_refresh_token(data: dict) -> str:
    """Create JWT refresh token"""
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    to_encode.update({"exp": expire, "type": "refresh"})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt
```
- **Purpose**: Create long-lived token for getting new access tokens
- **Expiration**: 7 days (longer than access token)
- **`type: "refresh"`**: Distinguish from access tokens
- **Usage**: When access token expires, use refresh token to get new one
- **Security**: Stored client-side, used less frequently

---

### Token Decoding

```python
def decode_token(token: str) -> Optional[dict]:
    """Decode and validate JWT token"""
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        return payload
    except JWTError:
        return None
```
- **Purpose**: Validate and extract data from JWT
- **`jwt.decode()`**: Verifies signature and expiration
- **Returns**: Payload dictionary or None if invalid
- **JWTError catches**:
  - Expired tokens
  - Invalid signatures
  - Malformed tokens
- **Note**: `algorithms` parameter prevents algorithm confusion attacks

---

### Get Current User Dependency

```python
async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
) -> User:
```
- **Purpose**: FastAPI dependency to get authenticated user
- **async**: Supports async database operations
- **Parameters**:
  - `token`: Extracted from Authorization header via oauth2_scheme
  - `db`: Database session for user lookup
- **Returns**: User object from database

```python
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
```
- **Purpose**: Reusable exception for auth failures
- **401 UNAUTHORIZED**: Standard HTTP status for auth errors
- **WWW-Authenticate header**: Tells client to use Bearer auth

```python
    payload = decode_token(token)
    if payload is None:
        raise credentials_exception
```
- **Decode token**: Validate and extract payload
- **If invalid**: Raise 401 error

```python
    user_id: str = payload.get("sub")
    if user_id is None:
        raise credentials_exception
```
- **`sub`**: Standard JWT claim for "subject" (user ID)
- **If missing**: Token is invalid

```python
    user = db.query(User).filter(User.id == user_id).first()
    if user is None:
        raise credentials_exception
```
- **Database lookup**: Find user by ID
- **If not found**: User deleted or token forged

```python
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is inactive"
        )
    
    return user
```
- **Check active**: Ensure user account is not deactivated
- **403 FORBIDDEN**: Different from 401 (authenticated but not allowed)
- **Return user**: User object available in endpoint

---

### Role-Based Access Control

```python
def require_roles(*allowed_roles: str):
    """Dependency to require specific user roles"""
    async def role_checker(current_user: User = Depends(get_current_user)) -> User:
        if current_user.user_type not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Access denied. Required roles: {', '.join(allowed_roles)}"
            )
        return current_user
    return role_checker
```
- **Purpose**: Create role-checking dependencies dynamically
- **`*allowed_roles`**: Accept any number of role strings
- **Closure**: Returns inner function that checks roles
- **Usage**: `@router.get("/admin", dependencies=[Depends(require_admin)])`

```python
require_admin = require_roles("admin")
require_agent = require_roles("admin", "agent")
require_customer = require_roles("admin", "agent", "employee", "client")
```
- **Purpose**: Pre-built role requirements for common cases
- **require_admin**: Only admins
- **require_agent**: Admins and agents
- **require_customer**: All authenticated users

---

## Usage Examples

### In API Endpoints

```python
from app.core.security import get_current_user, require_admin

@router.get("/me")
async def get_my_profile(current_user: User = Depends(get_current_user)):
    return current_user

@router.get("/admin-only")
async def admin_endpoint(current_user: User = Depends(require_admin)):
    return {"message": "Welcome, admin!"}
```

### Password Hashing

```python
from app.core.security import get_password_hash, verify_password

# When creating user
hashed = get_password_hash("mypassword123")
# Store 'hashed' in database

# When logging in
is_valid = verify_password("mypassword123", stored_hash)
if is_valid:
    # Login successful
```

### Token Creation

```python
from app.core.security import create_access_token, create_refresh_token

# After successful login
access_token = create_access_token(data={"sub": user.id})
refresh_token = create_refresh_token(data={"sub": user.id})

return {
    "access_token": access_token,
    "refresh_token": refresh_token,
    "token_type": "bearer"
}
```
