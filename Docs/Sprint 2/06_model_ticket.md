# Ticket Model (ticket.py)

## File: `backend/app/models/ticket.py`

## Purpose
This module defines the SQLAlchemy ORM models for Ticket, Message, TicketEvent (audit trail), and Attachment entities.

---

## Complete Code

```python
"""
Ticket Model - Support tickets and related data
"""

import uuid
from sqlalchemy import Column, String, Text, Boolean, Enum, DateTime, Float, ForeignKey, Integer
from sqlalchemy.orm import relationship
from datetime import datetime

from app.db.base import Base, TimestampMixin


class Ticket(Base, TimestampMixin):
    """Support ticket model"""
    
    __tablename__ = "tickets"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    subject = Column(String(500), nullable=False)
    description = Column(Text, nullable=False)
    category = Column(
        Enum('IT', 'HR', 'Facilities', name='ticket_category_enum'),
        nullable=True  # Will be set by AI classifier
    )
    sub_category = Column(String(100), nullable=True)
    priority = Column(
        Enum('High', 'Medium', 'Low', name='ticket_priority_enum'),
        default='Medium'
    )
    status = Column(
        Enum('Open', 'In Progress', 'Waiting', 'Resolved', 'Closed', name='ticket_status_enum'),
        default='Open'
    )
    
    # Foreign keys
    created_by = Column(String(36), ForeignKey('users.id'), nullable=False)
    assigned_to = Column(String(36), ForeignKey('users.id'), nullable=True)
    
    # AI-generated scores
    classification_confidence = Column(Float, nullable=True)
    priority_score = Column(Float, nullable=True)
    
    # SLA tracking
    sla_deadline = Column(DateTime, nullable=True)
    closed_at = Column(DateTime, nullable=True)
    
    # Relationships
    creator = relationship("User", back_populates="created_tickets", foreign_keys=[created_by])
    assignee = relationship("User", back_populates="assigned_tickets", foreign_keys=[assigned_to])
    messages = relationship("Message", back_populates="ticket", cascade="all, delete-orphan")
    events = relationship("TicketEvent", back_populates="ticket", cascade="all, delete-orphan")
    attachments = relationship("Attachment", back_populates="ticket", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Ticket {self.id[:8]} - {self.subject[:30]}>"


class Message(Base):
    """Chat messages within a ticket"""
    
    __tablename__ = "messages"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    ticket_id = Column(String(36), ForeignKey('tickets.id'), nullable=False)
    sender_id = Column(String(36), ForeignKey('users.id'), nullable=False)
    sender_type = Column(
        Enum('customer', 'agent', 'system', name='sender_type_enum'),
        nullable=False
    )
    content = Column(Text, nullable=False)
    is_internal = Column(Boolean, default=False)  # Internal notes for agents
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    ticket = relationship("Ticket", back_populates="messages")
    sender = relationship("User", back_populates="messages")
    
    def __repr__(self):
        return f"<Message {self.id[:8]} on Ticket {self.ticket_id[:8]}>"


class TicketEvent(Base):
    """Audit trail for ticket changes"""
    
    __tablename__ = "ticket_events"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    ticket_id = Column(String(36), ForeignKey('tickets.id'), nullable=False)
    event_type = Column(String(50), nullable=False)  # created, assigned, status_changed, closed
    old_value = Column(Text, nullable=True)  # JSON string
    new_value = Column(Text, nullable=True)  # JSON string
    performed_by = Column(String(36), ForeignKey('users.id'), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    ticket = relationship("Ticket", back_populates="events")
    
    def __repr__(self):
        return f"<TicketEvent {self.event_type} on {self.ticket_id[:8]}>"


class Attachment(Base):
    """File attachments for tickets and messages"""
    
    __tablename__ = "attachments"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    ticket_id = Column(String(36), ForeignKey('tickets.id'), nullable=True)
    message_id = Column(String(36), ForeignKey('messages.id'), nullable=True)
    file_name = Column(String(255), nullable=False)
    file_path = Column(String(1000), nullable=False)
    file_size = Column(Integer, nullable=False)
    mime_type = Column(String(100), nullable=True)
    uploaded_by = Column(String(36), ForeignKey('users.id'), nullable=True)
    uploaded_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    ticket = relationship("Ticket", back_populates="attachments")
    
    def __repr__(self):
        return f"<Attachment {self.file_name}>"
```

---

## Line-by-Line Explanation

### Ticket Model - Core Fields

```python
class Ticket(Base, TimestampMixin):
    """Support ticket model"""
    
    __tablename__ = "tickets"
```
- **Purpose**: Main support ticket entity
- **Table name**: `tickets`
- **Inherits**: Base (SQLAlchemy) + TimestampMixin (timestamps)

```python
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
```
- **Primary key**: UUID for each ticket
- **Format**: `550e8400-e29b-41d4-a716-446655440000`

```python
    subject = Column(String(500), nullable=False)
```
- **Purpose**: Ticket title/summary
- **Length**: Up to 500 characters
- **Required**: Yes

```python
    description = Column(Text, nullable=False)
```
- **Purpose**: Detailed problem description
- **Text type**: Unlimited length (vs String which has max)
- **Required**: Yes

---

### Ticket Model - Classification Fields

```python
    category = Column(
        Enum('IT', 'HR', 'Facilities', name='ticket_category_enum'),
        nullable=True  # Will be set by AI classifier
    )
```
- **Purpose**: Ticket department/category
- **Values**: IT, HR, Facilities
- **nullable=True**: AI sets this after creation
- **AI Classification**: Sprint 3 feature

```python
    sub_category = Column(String(100), nullable=True)
```
- **Purpose**: More specific classification
- **Examples**: "Hardware", "Software", "Network" (under IT)
- **Optional**: Additional granularity

```python
    priority = Column(
        Enum('High', 'Medium', 'Low', name='ticket_priority_enum'),
        default='Medium'
    )
```
- **Purpose**: Urgency level
- **Default**: Medium (safest default)
- **SLA Impact**:
  - High: 2-hour response
  - Medium: 24-hour response
  - Low: 48-hour response

```python
    status = Column(
        Enum('Open', 'In Progress', 'Waiting', 'Resolved', 'Closed', name='ticket_status_enum'),
        default='Open'
    )
```
- **Purpose**: Ticket lifecycle state
- **States**:
  - `Open`: New, unassigned
  - `In Progress`: Agent working on it
  - `Waiting`: Waiting for customer response
  - `Resolved`: Solution provided
  - `Closed`: Confirmed resolved
- **Default**: Open (new tickets)

---

### Ticket Model - Foreign Keys

```python
    created_by = Column(String(36), ForeignKey('users.id'), nullable=False)
```
- **Purpose**: Who created the ticket
- **ForeignKey**: References users.id
- **Required**: Every ticket has a creator
- **SQL**: `FOREIGN KEY (created_by) REFERENCES users(id)`

```python
    assigned_to = Column(String(36), ForeignKey('users.id'), nullable=True)
```
- **Purpose**: Agent assigned to ticket
- **nullable=True**: New tickets are unassigned
- **Set when**: Agent picks up or admin assigns

---

### Ticket Model - AI Scores

```python
    classification_confidence = Column(Float, nullable=True)
```
- **Purpose**: AI's confidence in category prediction
- **Range**: 0.0 to 1.0 (0% to 100%)
- **Usage**: Flag low-confidence for human review
- **Example**: 0.92 = 92% confident it's IT

```python
    priority_score = Column(Float, nullable=True)
```
- **Purpose**: AI's computed priority score
- **Formula**: Weighted combination of keywords, user role, business impact
- **Usage**: Determine High/Medium/Low priority

---

### Ticket Model - SLA Tracking

```python
    sla_deadline = Column(DateTime, nullable=True)
```
- **Purpose**: When ticket must be resolved by
- **Calculation**: created_at + SLA hours based on priority
- **Usage**: Dashboard shows overdue tickets in red

```python
    closed_at = Column(DateTime, nullable=True)
```
- **Purpose**: When ticket was closed
- **Set when**: Status changes to Resolved/Closed
- **Analytics**: Measure resolution time

---

### Ticket Model - Relationships

```python
    creator = relationship("User", back_populates="created_tickets", foreign_keys=[created_by])
```
- **Purpose**: Link to user who created ticket
- **Usage**: `ticket.creator` returns User object
- **`foreign_keys`**: Specify which FK (ticket has 2 FKs to User)

```python
    assignee = relationship("User", back_populates="assigned_tickets", foreign_keys=[assigned_to])
```
- **Purpose**: Link to assigned agent
- **Usage**: `ticket.assignee` returns User object or None

```python
    messages = relationship("Message", back_populates="ticket", cascade="all, delete-orphan")
```
- **Purpose**: Chat messages in ticket
- **One-to-many**: One ticket has many messages
- **cascade="all, delete-orphan"**: 
  - Delete ticket → all messages deleted
  - Remove message from ticket → message deleted

```python
    events = relationship("TicketEvent", back_populates="ticket", cascade="all, delete-orphan")
```
- **Purpose**: Audit trail of changes
- **Usage**: `ticket.events` returns list of events
- **History**: What changed, when, by whom

```python
    attachments = relationship("Attachment", back_populates="ticket", cascade="all, delete-orphan")
```
- **Purpose**: File attachments
- **Usage**: `ticket.attachments` returns list of files

---

### Message Model

```python
class Message(Base):
    """Chat messages within a ticket"""
    
    __tablename__ = "messages"
```
- **Purpose**: Individual chat messages
- **Note**: No TimestampMixin (only has created_at, no updated)

```python
    ticket_id = Column(String(36), ForeignKey('tickets.id'), nullable=False)
```
- **Purpose**: Which ticket this message belongs to
- **Required**: Every message is on a ticket

```python
    sender_id = Column(String(36), ForeignKey('users.id'), nullable=False)
```
- **Purpose**: Who sent the message
- **Required**: Every message has a sender

```python
    sender_type = Column(
        Enum('customer', 'agent', 'system', name='sender_type_enum'),
        nullable=False
    )
```
- **Purpose**: Type of sender
- **Values**:
  - `customer`: Person who created ticket
  - `agent`: Support staff
  - `system`: Automated messages
- **Usage**: Different display styles in UI

```python
    content = Column(Text, nullable=False)
```
- **Purpose**: Message text
- **Text type**: Can be long messages

```python
    is_internal = Column(Boolean, default=False)
```
- **Purpose**: Internal notes only visible to agents
- **Default**: False (visible to customer)
- **Usage**: Agents can add notes customers don't see

---

### TicketEvent Model (Audit Trail)

```python
class TicketEvent(Base):
    """Audit trail for ticket changes"""
    
    __tablename__ = "ticket_events"
```
- **Purpose**: Log every change to a ticket
- **Compliance**: Required for audit trails
- **Debugging**: See what happened and when

```python
    event_type = Column(String(50), nullable=False)
```
- **Purpose**: Type of change
- **Values**: 'created', 'assigned', 'status_changed', 'closed', 'updated'

```python
    old_value = Column(Text, nullable=True)
    new_value = Column(Text, nullable=True)
```
- **Purpose**: Before and after values
- **Format**: JSON strings
- **Example**: `{"status": "Open"}` → `{"status": "In Progress"}`

```python
    performed_by = Column(String(36), ForeignKey('users.id'), nullable=True)
```
- **Purpose**: Who made the change
- **nullable=True**: Some changes are automated

---

### Attachment Model

```python
class Attachment(Base):
    """File attachments for tickets and messages"""
    
    __tablename__ = "attachments"
```
- **Purpose**: Track uploaded files
- **Metadata**: File info stored here, actual file stored elsewhere

```python
    file_name = Column(String(255), nullable=False)
    file_path = Column(String(1000), nullable=False)
```
- **file_name**: Original file name (e.g., "screenshot.png")
- **file_path**: Where file is stored (e.g., S3 URL)

```python
    file_size = Column(Integer, nullable=False)
```
- **Purpose**: File size in bytes
- **Usage**: Validate max upload size

```python
    mime_type = Column(String(100), nullable=True)
```
- **Purpose**: File type (e.g., "image/png", "application/pdf")
- **Usage**: Determine how to display/handle file

---

## Usage Examples

```python
from app.models.ticket import Ticket, Message, TicketEvent

# Create ticket
ticket = Ticket(
    subject="VPN Not Working",
    description="Cannot connect to VPN since this morning...",
    created_by=user.id,
    priority="High"
)
db.add(ticket)
db.commit()

# Add message
message = Message(
    ticket_id=ticket.id,
    sender_id=user.id,
    sender_type="customer",
    content="Any update on this?"
)
db.add(message)
db.commit()

# Access relationships
print(ticket.creator.full_name)  # "John Doe"
print(len(ticket.messages))  # 1
```

---

## Ticket Lifecycle

```
Open → In Progress → Waiting → Resolved → Closed
  │         │            │          │
  │         │            ↓          ↓
  │         └─── Customer responds ─┘
  │
  └──── Agent picks up ticket
```
