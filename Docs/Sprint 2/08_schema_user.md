# User Schemas (user.py)

## File: `backend/app/schemas/user.py`

## Purpose
This module defines Pydantic schemas for request validation and response serialization for User and Agent entities. Schemas ensure data integrity and provide automatic API documentation.

---

## Complete Code

```python
"""
User Schemas - Request/Response models for User API
"""

from pydantic import BaseModel, EmailStr, Field, ConfigDict
from typing import Optional, List
from datetime import datetime
from enum import Enum


class UserType(str, Enum):
    employee = "employee"
    client = "client"
    agent = "agent"
    admin = "admin"


class AgentCategory(str, Enum):
    IT = "IT"
    HR = "HR"
    Facilities = "Facilities"
    General = "General"


class AgentStatus(str, Enum):
    online = "online"
    busy = "busy"
    away = "away"
    offline = "offline"


# ============== User Schemas ==============

class UserBase(BaseModel):
    """Base user fields"""
    email: EmailStr
    first_name: str = Field(..., min_length=1, max_length=100)
    last_name: str = Field(..., min_length=1, max_length=100)
    user_type: UserType
    department: Optional[str] = None
    company_name: Optional[str] = None


class UserCreate(UserBase):
    """Schema for creating a new user"""
    password: str = Field(..., min_length=8, max_length=100)


class UserUpdate(BaseModel):
    """Schema for updating user info"""
    first_name: Optional[str] = Field(None, min_length=1, max_length=100)
    last_name: Optional[str] = Field(None, min_length=1, max_length=100)
    department: Optional[str] = None
    company_name: Optional[str] = None
    is_active: Optional[bool] = None


class UserResponse(BaseModel):
    """Schema for user response"""
    id: str
    email: EmailStr
    first_name: str
    last_name: str
    user_type: UserType
    department: Optional[str] = None
    company_name: Optional[str] = None
    is_active: bool
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


class UserListResponse(BaseModel):
    """Schema for paginated user list"""
    users: List[UserResponse]
    total: int
    page: int
    per_page: int


# ============== Auth Schemas ==============

class Token(BaseModel):
    """JWT token response"""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class LoginRequest(BaseModel):
    """JSON login request"""
    email: EmailStr
    password: str


class PasswordChange(BaseModel):
    """Password change request"""
    current_password: str
    new_password: str = Field(..., min_length=8)


# ============== Agent Schemas ==============

class AgentCreate(BaseModel):
    """Create agent profile"""
    user_id: str
    agent_category: AgentCategory
    specializations: Optional[List[str]] = None
    max_concurrent_tickets: Optional[int] = 10


class AgentUpdate(BaseModel):
    """Update agent profile"""
    agent_category: Optional[AgentCategory] = None
    specializations: Optional[List[str]] = None
    max_concurrent_tickets: Optional[int] = None
    current_status: Optional[AgentStatus] = None


class AgentResponse(BaseModel):
    """Agent response"""
    id: str
    user_id: str
    agent_category: AgentCategory
    specializations: Optional[List[str]] = None
    max_concurrent_tickets: int
    current_status: AgentStatus
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)
```

---

## Line-by-Line Explanation

### Imports Section

```python
from pydantic import BaseModel, EmailStr, Field, ConfigDict
```
- **BaseModel**: Base class for all Pydantic schemas
- **EmailStr**: Validates email format
- **Field**: Add validation constraints
- **ConfigDict**: Configuration for model behavior

```python
from typing import Optional, List
from datetime import datetime
from enum import Enum
```
- **Optional**: Fields that can be None
- **List**: For array fields
- **datetime**: For timestamp fields
- **Enum**: For restricted value sets

---

### Enums

```python
class UserType(str, Enum):
    employee = "employee"
    client = "client"
    agent = "agent"
    admin = "admin"
```
- **Purpose**: Valid user types
- **Inherits from str**: Allows string comparison
- **Inherits from Enum**: Restricts to these values only
- **Usage in API**: Request must use one of these values

```python
class AgentCategory(str, Enum):
    IT = "IT"
    HR = "HR"
    Facilities = "Facilities"
    General = "General"
```
- **Purpose**: Agent specialization areas
- **Usage**: Route tickets to appropriate agents

```python
class AgentStatus(str, Enum):
    online = "online"
    busy = "busy"
    away = "away"
    offline = "offline"
```
- **Purpose**: Agent availability status
- **Routing logic**: Only assign to "online" agents

---

### UserBase Schema

```python
class UserBase(BaseModel):
    """Base user fields"""
    email: EmailStr
```
- **Purpose**: Common fields for create/read
- **EmailStr**: Automatically validates email format
- **Invalid**: "not-an-email" → Validation error

```python
    first_name: str = Field(..., min_length=1, max_length=100)
    last_name: str = Field(..., min_length=1, max_length=100)
```
- **Field(...)**: `...` means required
- **min_length=1**: At least 1 character
- **max_length=100**: At most 100 characters
- **Validation**: Rejects empty strings

```python
    user_type: UserType
```
- **Type**: Our UserType enum
- **Validation**: Must be employee/client/agent/admin

```python
    department: Optional[str] = None
    company_name: Optional[str] = None
```
- **Optional[str]**: Can be string or None
- **Default None**: Not required
- **Usage**: department for employees, company_name for clients

---

### UserCreate Schema

```python
class UserCreate(UserBase):
    """Schema for creating a new user"""
    password: str = Field(..., min_length=8, max_length=100)
```
- **Inherits UserBase**: Gets all base fields
- **Adds password**: Only needed for creation
- **min_length=8**: Password must be at least 8 characters
- **Security**: Never return password in response

---

### UserUpdate Schema

```python
class UserUpdate(BaseModel):
    """Schema for updating user info"""
    first_name: Optional[str] = Field(None, min_length=1, max_length=100)
```
- **Doesn't inherit UserBase**: Different validation rules
- **All fields Optional**: Only send what you want to change
- **Field(None, ...)**: Default is None if not provided

```python
    is_active: Optional[bool] = None
```
- **Purpose**: Enable/disable user account
- **Admin use**: Deactivate users instead of deleting

---

### UserResponse Schema

```python
class UserResponse(BaseModel):
    """Schema for user response"""
    id: str
    email: EmailStr
    first_name: str
    last_name: str
    user_type: UserType
```
- **Purpose**: What API returns for user data
- **No password**: Never expose password hash

```python
    department: Optional[str] = None
    company_name: Optional[str] = None
    is_active: bool
    created_at: datetime
```
- **includes timestamps**: Show when user was created
- **is_active**: Show account status

```python
    model_config = ConfigDict(from_attributes=True)
```
- **from_attributes=True**: Can create from SQLAlchemy model
- **Usage**: `UserResponse.model_validate(user_model)`
- **SQLAlchemy integration**: Seamlessly convert DB objects

---

### Token Schema

```python
class Token(BaseModel):
    """JWT token response"""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
```
- **Purpose**: Login response format
- **access_token**: Short-lived token for API calls
- **refresh_token**: Long-lived token to get new access tokens
- **token_type**: Always "bearer" for JWT

---

### LoginRequest Schema

```python
class LoginRequest(BaseModel):
    """JSON login request"""
    email: EmailStr
    password: str
```
- **Purpose**: Alternative to form-based login
- **Usage**: POST /api/v1/auth/login/json
- **More RESTful**: JSON body vs form data

---

### PasswordChange Schema

```python
class PasswordChange(BaseModel):
    """Password change request"""
    current_password: str
    new_password: str = Field(..., min_length=8)
```
- **current_password**: Verify user knows current password
- **new_password**: Must meet minimum length
- **Security**: Prevent password change without authentication

---

### Agent Schemas

```python
class AgentCreate(BaseModel):
    """Create agent profile"""
    user_id: str
    agent_category: AgentCategory
    specializations: Optional[List[str]] = None
    max_concurrent_tickets: Optional[int] = 10
```
- **user_id**: Link to existing user
- **agent_category**: Required - what type of agent
- **specializations**: Optional list of skills
- **max_concurrent_tickets**: Workload limit

```python
class AgentResponse(BaseModel):
    """Agent response"""
    id: str
    user_id: str
    agent_category: AgentCategory
    specializations: Optional[List[str]] = None
    max_concurrent_tickets: int
    current_status: AgentStatus
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)
```
- **Returns all agent info**
- **current_status**: Real-time availability
- **model_config**: SQLAlchemy → Pydantic conversion

---

## Validation Examples

### Valid Request
```json
{
  "email": "john@example.com",
  "password": "secure123",
  "first_name": "John",
  "last_name": "Doe",
  "user_type": "employee",
  "department": "Engineering"
}
```

### Invalid Requests and Errors

```json
// Invalid email
{
  "email": "not-an-email",
  "password": "secure123",
  ...
}
// Error: "value is not a valid email address"

// Password too short
{
  "email": "john@example.com",
  "password": "123",
  ...
}
// Error: "String should have at least 8 characters"

// Invalid user_type
{
  "email": "john@example.com",
  "user_type": "superadmin",
  ...
}
// Error: "Input should be 'employee', 'client', 'agent' or 'admin'"
```

---

## Usage in FastAPI

```python
from fastapi import APIRouter
from app.schemas.user import UserCreate, UserResponse

router = APIRouter()

@router.post("/users", response_model=UserResponse)
async def create_user(user_data: UserCreate):
    # FastAPI automatically:
    # 1. Parses JSON body
    # 2. Validates against UserCreate schema
    # 3. Returns 422 if validation fails
    # 4. Gives you typed user_data object
    
    user = create_user_in_db(user_data)
    
    # FastAPI automatically:
    # 1. Converts response to UserResponse schema
    # 2. Excludes fields not in schema (like password_hash)
    # 3. Serializes to JSON
    return user
```
