"""
Ticket Schemas - Request and Response models for Ticket API
"""

from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum


class TicketCategory(str, Enum):
    IT = "IT"
    HR = "HR"
    Facilities = "Facilities"


class TicketPriority(str, Enum):
    High = "High"
    Medium = "Medium"
    Low = "Low"


class TicketStatus(str, Enum):
    Open = "Open"
    InProgress = "In Progress"
    Waiting = "Waiting"
    Resolved = "Resolved"
    Closed = "Closed"


class SenderType(str, Enum):
    customer = "customer"
    agent = "agent"
    system = "system"


# ============== Ticket Schemas ==============

class TicketBase(BaseModel):
    """Base ticket schema"""
    subject: str = Field(..., min_length=5, max_length=500)
    description: str = Field(..., min_length=10)


class TicketCreate(TicketBase):
    """Schema for creating a new ticket"""
    category: Optional[TicketCategory] = None  # Will be set by AI if not provided
    priority: Optional[TicketPriority] = None  # Will be set by AI if not provided


class TicketUpdate(BaseModel):
    """Schema for updating a ticket"""
    subject: Optional[str] = Field(None, min_length=5, max_length=500)
    description: Optional[str] = Field(None, min_length=10)
    category: Optional[TicketCategory] = None
    sub_category: Optional[str] = None
    priority: Optional[TicketPriority] = None
    status: Optional[TicketStatus] = None
    assigned_to: Optional[str] = None


class TicketAssign(BaseModel):
    """Schema for assigning a ticket"""
    agent_id: str


class TicketStatusUpdate(BaseModel):
    """Schema for updating ticket status"""
    status: TicketStatus
    comment: Optional[str] = None  # Optional message when changing status


class TicketResponse(TicketBase):
    """Schema for ticket response"""
    id: str
    category: Optional[TicketCategory]
    sub_category: Optional[str]
    priority: TicketPriority
    status: TicketStatus
    created_by: str
    assigned_to: Optional[str]
    classification_confidence: Optional[float]
    priority_score: Optional[float]
    sla_deadline: Optional[datetime]
    created_at: datetime
    updated_at: datetime
    closed_at: Optional[datetime]
    
    # Populated from relationships
    creator_name: Optional[str] = None
    assignee_name: Optional[str] = None
    message_count: Optional[int] = None
    
    class Config:
        from_attributes = True


class TicketListResponse(BaseModel):
    """Paginated list of tickets"""
    tickets: List[TicketResponse]
    total: int
    page: int
    per_page: int


class TicketDetailResponse(TicketResponse):
    """Detailed ticket response with messages"""
    messages: List["MessageResponse"] = []
    events: List["TicketEventResponse"] = []


# ============== Message Schemas ==============

class MessageBase(BaseModel):
    """Base message schema"""
    content: str = Field(..., min_length=1)


class MessageCreate(MessageBase):
    """Schema for creating a message"""
    is_internal: bool = False  # For agent internal notes


class MessageResponse(MessageBase):
    """Schema for message response"""
    id: str
    ticket_id: str
    sender_id: str
    sender_type: SenderType
    is_internal: bool
    created_at: datetime
    
    # Populated from relationship
    sender_name: Optional[str] = None
    
    class Config:
        from_attributes = True


# ============== Ticket Event Schemas ==============

class TicketEventResponse(BaseModel):
    """Schema for ticket event response"""
    id: str
    ticket_id: str
    event_type: str
    old_value: Optional[str]
    new_value: Optional[str]
    performed_by: Optional[str]
    created_at: datetime
    
    # Populated from relationship
    performer_name: Optional[str] = None
    
    class Config:
        from_attributes = True


# ============== Queue/Dashboard Schemas ==============

class AgentQueueItem(BaseModel):
    """Ticket item for agent queue"""
    id: str
    subject: str
    category: Optional[TicketCategory]
    priority: TicketPriority
    status: TicketStatus
    created_at: datetime
    sla_deadline: Optional[datetime]
    customer_name: str
    is_overdue: bool = False


class AgentDashboardStats(BaseModel):
    """Agent dashboard statistics"""
    open_tickets: int
    high_priority: int
    medium_priority: int
    low_priority: int
    closed_today: int
    avg_response_time_minutes: float
    satisfaction_score: float


class TicketStats(BaseModel):
    """Overall ticket statistics"""
    total_tickets: int
    open_tickets: int
    in_progress_tickets: int
    resolved_tickets: int
    closed_tickets: int
    by_category: dict
    by_priority: dict


# Update forward references
TicketDetailResponse.model_rebuild()
