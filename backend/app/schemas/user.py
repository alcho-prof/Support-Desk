"""
User Schemas - Request and Response models for User API
"""

from pydantic import BaseModel, EmailStr, Field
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
    """Base user schema"""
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
    """Schema for updating a user"""
    first_name: Optional[str] = Field(None, min_length=1, max_length=100)
    last_name: Optional[str] = Field(None, min_length=1, max_length=100)
    department: Optional[str] = None
    company_name: Optional[str] = None
    is_active: Optional[bool] = None


class UserResponse(UserBase):
    """Schema for user response"""
    id: str
    is_active: bool
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class UserListResponse(BaseModel):
    """Paginated list of users"""
    users: List[UserResponse]
    total: int
    page: int
    per_page: int


# ============== Agent Schemas ==============

class AgentBase(BaseModel):
    """Base agent schema"""
    agent_category: AgentCategory
    specializations: Optional[List[str]] = []
    max_concurrent_tickets: int = 10


class AgentCreate(AgentBase):
    """Schema for creating an agent profile"""
    user_id: str


class AgentUpdate(BaseModel):
    """Schema for updating agent profile"""
    agent_category: Optional[AgentCategory] = None
    specializations: Optional[List[str]] = None
    max_concurrent_tickets: Optional[int] = None
    current_status: Optional[AgentStatus] = None


class AgentResponse(AgentBase):
    """Schema for agent response"""
    id: str
    user_id: str
    current_status: AgentStatus
    created_at: datetime
    updated_at: datetime
    
    # Include user details
    user: Optional[UserResponse] = None
    
    class Config:
        from_attributes = True


# ============== Auth Schemas ==============

class Token(BaseModel):
    """JWT token response"""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class TokenPayload(BaseModel):
    """JWT token payload"""
    sub: str
    exp: datetime
    type: str


class LoginRequest(BaseModel):
    """Login request schema"""
    email: EmailStr
    password: str


class PasswordChange(BaseModel):
    """Password change request"""
    current_password: str
    new_password: str = Field(..., min_length=8, max_length=100)


class PasswordReset(BaseModel):
    """Password reset request"""
    email: EmailStr
