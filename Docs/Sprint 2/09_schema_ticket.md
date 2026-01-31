# Ticket Schemas (ticket.py)

## File: `backend/app/schemas/ticket.py`

## Purpose
This module defines Pydantic schemas for request validation and response serialization for Ticket, Message, and related entities.

---

## Complete Code

```python
"""
Ticket Schemas - Request/Response models for Ticket API
"""

from pydantic import BaseModel, Field, ConfigDict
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


# ============== Message Schemas ==============

class MessageCreate(BaseModel):
    """Create a new message"""
    content: str = Field(..., min_length=1, max_length=10000)
    is_internal: bool = False  # Internal notes only visible to agents


class MessageResponse(BaseModel):
    """Message response"""
    id: str
    ticket_id: str
    sender_id: str
    sender_type: SenderType
    sender_name: Optional[str] = None  # Populated from relationship
    content: str
    is_internal: bool
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


# ============== Ticket Schemas ==============

class TicketCreate(BaseModel):
    """Create a new ticket"""
    subject: str = Field(..., min_length=5, max_length=500)
    description: str = Field(..., min_length=10, max_length=10000)
    category: Optional[TicketCategory] = None  # AI will classify if not provided
    priority: Optional[TicketPriority] = TicketPriority.Medium


class TicketUpdate(BaseModel):
    """Update ticket fields"""
    subject: Optional[str] = Field(None, min_length=5, max_length=500)
    description: Optional[str] = Field(None, min_length=10, max_length=10000)
    category: Optional[TicketCategory] = None
    priority: Optional[TicketPriority] = None


class TicketAssign(BaseModel):
    """Assign ticket to agent"""
    agent_id: str


class TicketStatusUpdate(BaseModel):
    """Update ticket status"""
    status: TicketStatus
    comment: Optional[str] = None  # Optional status change comment


class TicketResponse(BaseModel):
    """Ticket response"""
    id: str
    subject: str
    description: str
    category: Optional[TicketCategory] = None
    sub_category: Optional[str] = None
    priority: TicketPriority
    status: TicketStatus
    created_by: str
    creator_name: Optional[str] = None  # Populated from relationship
    assigned_to: Optional[str] = None
    assignee_name: Optional[str] = None  # Populated from relationship
    classification_confidence: Optional[float] = None
    priority_score: Optional[float] = None
    sla_deadline: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime
    message_count: int = 0  # Computed field
    
    model_config = ConfigDict(from_attributes=True)


class TicketDetailResponse(TicketResponse):
    """Ticket with messages and full details"""
    messages: List[MessageResponse] = []
    closed_at: Optional[datetime] = None


class TicketListResponse(BaseModel):
    """Paginated ticket list"""
    tickets: List[TicketResponse]
    total: int
    page: int
    per_page: int


class TicketStats(BaseModel):
    """Ticket statistics"""
    total_tickets: int
    open_tickets: int
    in_progress_tickets: int
    resolved_tickets: int
    high_priority: int
    avg_resolution_time_hours: Optional[float] = None
    tickets_by_category: dict = {}
```

---

## Line-by-Line Explanation

### Enums

```python
class TicketCategory(str, Enum):
    IT = "IT"
    HR = "HR"
    Facilities = "Facilities"
```
- **Purpose**: Valid ticket categories
- **Values**: IT (technical), HR (human resources), Facilities (building/office)
- **Usage**: Route to appropriate agent pool

```python
class TicketPriority(str, Enum):
    High = "High"
    Medium = "Medium"
    Low = "Low"
```
- **Purpose**: Urgency levels
- **SLA impact**:
  - High: 2 hours
  - Medium: 24 hours
  - Low: 48 hours

```python
class TicketStatus(str, Enum):
    Open = "Open"
    InProgress = "In Progress"
    Waiting = "Waiting"
    Resolved = "Resolved"
    Closed = "Closed"
```
- **Purpose**: Ticket lifecycle states
- **Flow**: Open → In Progress → Waiting/Resolved → Closed

```python
class SenderType(str, Enum):
    customer = "customer"
    agent = "agent"
    system = "system"
```
- **Purpose**: Message sender type
- **customer**: Person who created ticket
- **agent**: Support staff
- **system**: Automated messages (e.g., "Ticket assigned to Agent X")

---

### MessageCreate Schema

```python
class MessageCreate(BaseModel):
    """Create a new message"""
    content: str = Field(..., min_length=1, max_length=10000)
```
- **Purpose**: Data needed to create message
- **content required**: Can't send empty message
- **max 10000 chars**: Reasonable limit for chat

```python
    is_internal: bool = False
```
- **Purpose**: Mark as internal note
- **Default False**: Regular messages visible to customer
- **When True**: Only agents see this message

---

### MessageResponse Schema

```python
class MessageResponse(BaseModel):
    """Message response"""
    id: str
    ticket_id: str
    sender_id: str
    sender_type: SenderType
```
- **id**: Unique message identifier
- **ticket_id**: Which ticket this belongs to
- **sender_id**: Who sent it (user ID)
- **sender_type**: customer/agent/system

```python
    sender_name: Optional[str] = None
```
- **Purpose**: Display name of sender
- **Not in DB**: Populated from User relationship
- **Example**: "John Doe"

```python
    content: str
    is_internal: bool
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)
```
- **content**: Message text
- **is_internal**: Whether it's an internal note
- **created_at**: When message was sent
- **model_config**: Enable SQLAlchemy → Pydantic conversion

---

### TicketCreate Schema

```python
class TicketCreate(BaseModel):
    """Create a new ticket"""
    subject: str = Field(..., min_length=5, max_length=500)
```
- **subject required**: Title of the issue
- **min 5 chars**: Force descriptive subject
- **max 500 chars**: Keep it concise

```python
    description: str = Field(..., min_length=10, max_length=10000)
```
- **description required**: Detailed problem description
- **min 10 chars**: Force some detail
- **max 10000 chars**: Allow thorough explanation

```python
    category: Optional[TicketCategory] = None
```
- **Optional**: AI will classify if not provided
- **User can override**: If they know the category

```python
    priority: Optional[TicketPriority] = TicketPriority.Medium
```
- **Default Medium**: Safe default
- **Can be overridden**: By user or AI

---

### TicketUpdate Schema

```python
class TicketUpdate(BaseModel):
    """Update ticket fields"""
    subject: Optional[str] = Field(None, min_length=5, max_length=500)
    description: Optional[str] = Field(None, min_length=10, max_length=10000)
    category: Optional[TicketCategory] = None
    priority: Optional[TicketPriority] = None
```
- **All fields Optional**: Only send what you want to change
- **Same validation**: Min/max lengths still apply
- **Usage**: PATCH /api/v1/tickets/{id}

---

### TicketAssign Schema

```python
class TicketAssign(BaseModel):
    """Assign ticket to agent"""
    agent_id: str
```
- **Purpose**: Assign ticket to specific agent
- **agent_id**: User ID of the agent
- **Usage**: POST /api/v1/tickets/{id}/assign

---

### TicketStatusUpdate Schema

```python
class TicketStatusUpdate(BaseModel):
    """Update ticket status"""
    status: TicketStatus
```
- **status required**: New status value
- **Validation**: Must be valid status enum

```python
    comment: Optional[str] = None
```
- **Purpose**: Reason for status change
- **Example**: "Resolved - Password reset instructions sent"
- **Usage**: Added as a message to the ticket

---

### TicketResponse Schema

```python
class TicketResponse(BaseModel):
    """Ticket response"""
    id: str
    subject: str
    description: str
```
- **Core ticket info**: ID, subject, description

```python
    category: Optional[TicketCategory] = None
    sub_category: Optional[str] = None
```
- **category**: Main classification (IT/HR/Facilities)
- **sub_category**: More specific (e.g., "Hardware" under IT)

```python
    priority: TicketPriority
    status: TicketStatus
```
- **priority**: Urgency level
- **status**: Current lifecycle state

```python
    created_by: str
    creator_name: Optional[str] = None
    assigned_to: Optional[str] = None
    assignee_name: Optional[str] = None
```
- **created_by**: User ID who created ticket
- **creator_name**: Display name (from relationship)
- **assigned_to**: Agent user ID (if assigned)
- **assignee_name**: Agent display name

```python
    classification_confidence: Optional[float] = None
    priority_score: Optional[float] = None
```
- **classification_confidence**: AI confidence in category (0.0-1.0)
- **priority_score**: AI computed priority score

```python
    sla_deadline: Optional[datetime] = None
```
- **Purpose**: When ticket must be resolved
- **Calculated**: created_at + SLA hours

```python
    created_at: datetime
    updated_at: datetime
    message_count: int = 0
```
- **Timestamps**: When created/last updated
- **message_count**: Number of messages (computed)

---

### TicketDetailResponse Schema

```python
class TicketDetailResponse(TicketResponse):
    """Ticket with messages and full details"""
    messages: List[MessageResponse] = []
    closed_at: Optional[datetime] = None
```
- **Inherits TicketResponse**: All ticket fields
- **Adds messages**: Full message list
- **closed_at**: When ticket was closed

---

### TicketListResponse Schema

```python
class TicketListResponse(BaseModel):
    """Paginated ticket list"""
    tickets: List[TicketResponse]
    total: int
    page: int
    per_page: int
```
- **tickets**: Array of ticket objects
- **total**: Total count (for pagination)
- **page**: Current page number
- **per_page**: Items per page

---

### TicketStats Schema

```python
class TicketStats(BaseModel):
    """Ticket statistics"""
    total_tickets: int
    open_tickets: int
    in_progress_tickets: int
    resolved_tickets: int
    high_priority: int
    avg_resolution_time_hours: Optional[float] = None
    tickets_by_category: dict = {}
```
- **Purpose**: Dashboard statistics
- **Counts**: By status and priority
- **avg_resolution_time**: Mean time to resolve
- **tickets_by_category**: `{"IT": 50, "HR": 25, "Facilities": 10}`

---

## API Request/Response Examples

### Create Ticket
```json
// Request
POST /api/v1/tickets
{
  "subject": "Cannot connect to VPN",
  "description": "I've been trying to connect to the VPN since this morning but keep getting timeout errors. I've already restarted my computer.",
  "priority": "High"
}

// Response
{
  "id": "550e8400-e29b-41d4-a716...",
  "subject": "Cannot connect to VPN",
  "description": "I've been trying...",
  "category": "IT",  // Set by AI
  "priority": "High",
  "status": "Open",
  "created_by": "user-uuid-here",
  "creator_name": "John Doe",
  "classification_confidence": 0.95,
  "sla_deadline": "2026-01-30T12:00:00Z",
  "created_at": "2026-01-30T10:00:00Z",
  "updated_at": "2026-01-30T10:00:00Z",
  "message_count": 0
}
```

### Add Message
```json
// Request
POST /api/v1/tickets/{id}/messages
{
  "content": "Have you tried connecting from a different network?",
  "is_internal": false
}

// Response
{
  "id": "message-uuid",
  "ticket_id": "ticket-uuid",
  "sender_id": "agent-uuid",
  "sender_type": "agent",
  "sender_name": "Jane Agent",
  "content": "Have you tried connecting from a different network?",
  "is_internal": false,
  "created_at": "2026-01-30T10:30:00Z"
}
```

### Get Ticket Stats
```json
// Response
GET /api/v1/tickets/stats
{
  "total_tickets": 150,
  "open_tickets": 45,
  "in_progress_tickets": 30,
  "resolved_tickets": 75,
  "high_priority": 15,
  "avg_resolution_time_hours": 4.5,
  "tickets_by_category": {
    "IT": 80,
    "HR": 40,
    "Facilities": 30
  }
}
```
