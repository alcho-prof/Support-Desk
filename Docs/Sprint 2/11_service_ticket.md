# Ticket Service (ticket_service.py)

## File: `backend/app/services/ticket_service.py`

## Purpose
This module contains business logic for Ticket and Message operations. It handles ticket creation, assignment, status changes, and message management.

---

## Complete Code

```python
"""
Ticket Service - Business logic for ticket operations
"""

from sqlalchemy.orm import Session
from typing import Optional, Tuple, List
from datetime import datetime, timedelta
import json

from app.models.ticket import Ticket, Message, TicketEvent
from app.models.user import User, Agent
from app.schemas.ticket import TicketCreate, TicketUpdate, MessageCreate
from app.core.config import settings


class TicketService:
    """Service for ticket operations"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def get_by_id(self, ticket_id: str) -> Optional[Ticket]:
        """Get ticket by ID"""
        return self.db.query(Ticket).filter(Ticket.id == ticket_id).first()
    
    def get_tickets(
        self,
        skip: int = 0,
        limit: int = 20,
        status: Optional[str] = None,
        category: Optional[str] = None,
        priority: Optional[str] = None,
        created_by: Optional[str] = None,
        assigned_to: Optional[str] = None,
        search: Optional[str] = None
    ) -> Tuple[List[Ticket], int]:
        """Get paginated list of tickets with filters"""
        query = self.db.query(Ticket)
        
        if status:
            query = query.filter(Ticket.status == status)
        
        if category:
            query = query.filter(Ticket.category == category)
        
        if priority:
            query = query.filter(Ticket.priority == priority)
        
        if created_by:
            query = query.filter(Ticket.created_by == created_by)
        
        if assigned_to:
            query = query.filter(Ticket.assigned_to == assigned_to)
        
        if search:
            search_term = f"%{search}%"
            query = query.filter(
                (Ticket.subject.ilike(search_term)) |
                (Ticket.description.ilike(search_term))
            )
        
        # Order by priority (High first) and then by created date
        query = query.order_by(
            Ticket.priority.desc(),
            Ticket.created_at.desc()
        )
        
        total = query.count()
        tickets = query.offset(skip).limit(limit).all()
        
        return tickets, total
    
    def get_agent_queue(
        self,
        agent_user_id: str,
        skip: int = 0,
        limit: int = 20
    ) -> Tuple[List[Ticket], int]:
        """Get tickets assigned to a specific agent"""
        query = self.db.query(Ticket).filter(
            Ticket.assigned_to == agent_user_id,
            Ticket.status.in_(['Open', 'In Progress', 'Waiting'])
        ).order_by(
            Ticket.priority.desc(),
            Ticket.sla_deadline.asc()
        )
        
        total = query.count()
        tickets = query.offset(skip).limit(limit).all()
        
        return tickets, total
    
    def get_unassigned_tickets(
        self,
        category: Optional[str] = None
    ) -> List[Ticket]:
        """Get unassigned tickets for a category"""
        query = self.db.query(Ticket).filter(
            Ticket.assigned_to.is_(None),
            Ticket.status == 'Open'
        )
        
        if category:
            query = query.filter(Ticket.category == category)
        
        return query.order_by(
            Ticket.priority.desc(),
            Ticket.created_at.asc()
        ).limit(50).all()
    
    def create_ticket(
        self,
        ticket_data: TicketCreate,
        user_id: str,
        ai_classification: Optional[dict] = None
    ) -> Ticket:
        """Create a new ticket"""
        # Calculate SLA deadline based on priority
        priority = ticket_data.priority.value if ticket_data.priority else 'Medium'
        sla_hours = {
            'High': settings.SLA_HIGH_PRIORITY,
            'Medium': settings.SLA_MEDIUM_PRIORITY,
            'Low': settings.SLA_LOW_PRIORITY
        }.get(priority, 24)
        
        sla_deadline = datetime.utcnow() + timedelta(hours=sla_hours)
        
        # Get category from AI or user input
        category = ticket_data.category.value if ticket_data.category else None
        classification_confidence = None
        priority_score = None
        
        if ai_classification:
            category = ai_classification.get('category', category)
            classification_confidence = ai_classification.get('confidence')
            priority_score = ai_classification.get('priority_score')
            if ai_classification.get('priority'):
                priority = ai_classification['priority']
                # Recalculate SLA based on AI priority
                sla_hours = {
                    'High': settings.SLA_HIGH_PRIORITY,
                    'Medium': settings.SLA_MEDIUM_PRIORITY,
                    'Low': settings.SLA_LOW_PRIORITY
                }.get(priority, 24)
                sla_deadline = datetime.utcnow() + timedelta(hours=sla_hours)
        
        ticket = Ticket(
            subject=ticket_data.subject,
            description=ticket_data.description,
            category=category,
            priority=priority,
            status='Open',
            created_by=user_id,
            sla_deadline=sla_deadline,
            classification_confidence=classification_confidence,
            priority_score=priority_score
        )
        
        self.db.add(ticket)
        self.db.commit()
        self.db.refresh(ticket)
        
        # Log creation event
        self._log_event(ticket.id, 'created', None, ticket.subject, user_id)
        
        return ticket
    
    def update_ticket(
        self,
        ticket_id: str,
        ticket_data: TicketUpdate,
        updated_by: str
    ) -> Optional[Ticket]:
        """Update ticket fields"""
        ticket = self.get_by_id(ticket_id)
        if not ticket:
            return None
        
        update_data = ticket_data.model_dump(exclude_unset=True)
        
        for field, value in update_data.items():
            if value is not None:
                old_value = getattr(ticket, field)
                if hasattr(value, 'value'):  # Enum
                    value = value.value
                setattr(ticket, field, value)
                
                # Log significant changes
                if old_value != value:
                    self._log_event(
                        ticket_id, 
                        f'{field}_changed',
                        str(old_value),
                        str(value),
                        updated_by
                    )
        
        self.db.commit()
        self.db.refresh(ticket)
        
        return ticket
    
    def assign_ticket(
        self,
        ticket_id: str,
        agent_user_id: str,
        assigner_id: str
    ) -> Optional[Ticket]:
        """Assign ticket to an agent"""
        ticket = self.get_by_id(ticket_id)
        if not ticket:
            return None
        
        old_assignee = ticket.assigned_to
        ticket.assigned_to = agent_user_id
        
        if ticket.status == 'Open':
            ticket.status = 'In Progress'
        
        self.db.commit()
        self.db.refresh(ticket)
        
        # Log assignment
        self._log_event(
            ticket_id,
            'assigned',
            old_assignee,
            agent_user_id,
            assigner_id
        )
        
        return ticket
    
    def update_status(
        self,
        ticket_id: str,
        new_status: str,
        updated_by: str
    ) -> Optional[Ticket]:
        """Update ticket status"""
        ticket = self.get_by_id(ticket_id)
        if not ticket:
            return None
        
        old_status = ticket.status
        ticket.status = new_status
        
        if new_status in ['Resolved', 'Closed']:
            ticket.closed_at = datetime.utcnow()
        
        self.db.commit()
        self.db.refresh(ticket)
        
        # Log status change
        self._log_event(
            ticket_id,
            'status_changed',
            old_status,
            new_status,
            updated_by
        )
        
        return ticket
    
    def close_ticket(
        self,
        ticket_id: str,
        closed_by: str
    ) -> Optional[Ticket]:
        """Close a ticket"""
        return self.update_status(ticket_id, 'Closed', closed_by)
    
    def get_ticket_stats(self) -> dict:
        """Get ticket statistics"""
        from sqlalchemy import func
        
        total = self.db.query(Ticket).count()
        
        status_counts = dict(
            self.db.query(Ticket.status, func.count(Ticket.id))
            .group_by(Ticket.status)
            .all()
        )
        
        priority_counts = dict(
            self.db.query(Ticket.priority, func.count(Ticket.id))
            .group_by(Ticket.priority)
            .all()
        )
        
        category_counts = dict(
            self.db.query(Ticket.category, func.count(Ticket.id))
            .filter(Ticket.category.isnot(None))
            .group_by(Ticket.category)
            .all()
        )
        
        # Average resolution time
        resolved_tickets = self.db.query(Ticket).filter(
            Ticket.closed_at.isnot(None)
        ).all()
        
        avg_resolution_hours = None
        if resolved_tickets:
            total_hours = sum(
                (t.closed_at - t.created_at).total_seconds() / 3600
                for t in resolved_tickets
            )
            avg_resolution_hours = total_hours / len(resolved_tickets)
        
        return {
            "total_tickets": total,
            "open_tickets": status_counts.get('Open', 0),
            "in_progress_tickets": status_counts.get('In Progress', 0),
            "resolved_tickets": status_counts.get('Resolved', 0) + status_counts.get('Closed', 0),
            "high_priority": priority_counts.get('High', 0),
            "avg_resolution_time_hours": round(avg_resolution_hours, 2) if avg_resolution_hours else None,
            "tickets_by_category": category_counts
        }
    
    def _log_event(
        self,
        ticket_id: str,
        event_type: str,
        old_value: Optional[str],
        new_value: Optional[str],
        performed_by: Optional[str]
    ):
        """Log ticket event for audit trail"""
        event = TicketEvent(
            ticket_id=ticket_id,
            event_type=event_type,
            old_value=old_value,
            new_value=new_value,
            performed_by=performed_by
        )
        self.db.add(event)
        self.db.commit()


class MessageService:
    """Service for message operations"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def get_ticket_messages(
        self,
        ticket_id: str,
        include_internal: bool = False
    ) -> List[Message]:
        """Get all messages for a ticket"""
        query = self.db.query(Message).filter(Message.ticket_id == ticket_id)
        
        if not include_internal:
            query = query.filter(Message.is_internal == False)
        
        return query.order_by(Message.created_at.asc()).all()
    
    def create_message(
        self,
        ticket_id: str,
        sender_id: str,
        message_data: MessageCreate,
        sender_type: str = 'customer'
    ) -> Message:
        """Create a new message"""
        message = Message(
            ticket_id=ticket_id,
            sender_id=sender_id,
            sender_type=sender_type,
            content=message_data.content,
            is_internal=message_data.is_internal
        )
        
        self.db.add(message)
        self.db.commit()
        self.db.refresh(message)
        
        return message
```

---

## Line-by-Line Explanation

### TicketService Class

```python
class TicketService:
    """Service for ticket operations"""
    
    def __init__(self, db: Session):
        self.db = db
```
- **Purpose**: Encapsulate ticket business logic
- **Pattern**: Service layer between API and models

---

### get_tickets Method

```python
    def get_tickets(
        self,
        skip: int = 0,
        limit: int = 20,
        status: Optional[str] = None,
        category: Optional[str] = None,
        priority: Optional[str] = None,
        created_by: Optional[str] = None,
        assigned_to: Optional[str] = None,
        search: Optional[str] = None
    ) -> Tuple[List[Ticket], int]:
```
- **Purpose**: Flexible ticket listing with filters
- **Parameters**: All optional filters
- **Returns**: (tickets list, total count)

```python
        query = query.order_by(
            Ticket.priority.desc(),
            Ticket.created_at.desc()
        )
```
- **Order by priority**: High first
- **Then by date**: Newest first
- **Business logic**: Important tickets show first

---

### get_agent_queue Method

```python
    def get_agent_queue(
        self,
        agent_user_id: str,
        skip: int = 0,
        limit: int = 20
    ) -> Tuple[List[Ticket], int]:
        """Get tickets assigned to a specific agent"""
        query = self.db.query(Ticket).filter(
            Ticket.assigned_to == agent_user_id,
            Ticket.status.in_(['Open', 'In Progress', 'Waiting'])
        )
```
- **Purpose**: Get agent's active tickets
- **Filters**: Assigned to them + not closed

```python
        .order_by(
            Ticket.priority.desc(),
            Ticket.sla_deadline.asc()
        )
```
- **Order by priority**: High first
- **Then by SLA**: Soonest deadline first
- **Agent sees**: Most urgent tickets at top

---

### get_unassigned_tickets Method

```python
    def get_unassigned_tickets(
        self,
        category: Optional[str] = None
    ) -> List[Ticket]:
        """Get unassigned tickets for a category"""
        query = self.db.query(Ticket).filter(
            Ticket.assigned_to.is_(None),
            Ticket.status == 'Open'
        )
```
- **Purpose**: Find tickets needing assignment
- **`is_(None)`**: SQLAlchemy way to check NULL
- **Used by**: Routing system, agent dashboard

---

### create_ticket Method

```python
    def create_ticket(
        self,
        ticket_data: TicketCreate,
        user_id: str,
        ai_classification: Optional[dict] = None
    ) -> Ticket:
```
- **Purpose**: Create new ticket with AI integration
- **ai_classification**: Optional AI results

```python
        # Calculate SLA deadline based on priority
        priority = ticket_data.priority.value if ticket_data.priority else 'Medium'
        sla_hours = {
            'High': settings.SLA_HIGH_PRIORITY,       # 2 hours
            'Medium': settings.SLA_MEDIUM_PRIORITY,   # 24 hours
            'Low': settings.SLA_LOW_PRIORITY          # 48 hours
        }.get(priority, 24)
        
        sla_deadline = datetime.utcnow() + timedelta(hours=sla_hours)
```
- **SLA calculation**: Based on priority
- **Business rule**: High priority = faster response
- **Default**: 24 hours if unknown

```python
        if ai_classification:
            category = ai_classification.get('category', category)
            classification_confidence = ai_classification.get('confidence')
            priority_score = ai_classification.get('priority_score')
```
- **AI integration**: Override category/priority if AI provided
- **Confidence**: How sure AI is
- **Priority score**: AI's urgency assessment

```python
        self._log_event(ticket.id, 'created', None, ticket.subject, user_id)
```
- **Audit trail**: Log ticket creation
- **Compliance**: Track all changes

---

### assign_ticket Method

```python
    def assign_ticket(
        self,
        ticket_id: str,
        agent_user_id: str,
        assigner_id: str
    ) -> Optional[Ticket]:
        """Assign ticket to an agent"""
        ticket = self.get_by_id(ticket_id)
        if not ticket:
            return None
        
        old_assignee = ticket.assigned_to
        ticket.assigned_to = agent_user_id
```
- **Purpose**: Assign ticket to agent
- **Track old value**: For audit trail

```python
        if ticket.status == 'Open':
            ticket.status = 'In Progress'
```
- **Auto-transition**: Assignment means work starting
- **Business rule**: Open → In Progress on assign

---

### update_status Method

```python
    def update_status(
        self,
        ticket_id: str,
        new_status: str,
        updated_by: str
    ) -> Optional[Ticket]:
```
- **Purpose**: Change ticket status
- **Logged**: For audit trail

```python
        if new_status in ['Resolved', 'Closed']:
            ticket.closed_at = datetime.utcnow()
```
- **Track closure time**: For SLA and metrics
- **Business rule**: Mark when resolved

---

### get_ticket_stats Method

```python
    def get_ticket_stats(self) -> dict:
        """Get ticket statistics"""
        from sqlalchemy import func
```
- **Purpose**: Dashboard statistics
- **Import func**: SQL aggregate functions

```python
        status_counts = dict(
            self.db.query(Ticket.status, func.count(Ticket.id))
            .group_by(Ticket.status)
            .all()
        )
```
- **Group by status**: COUNT per status
- **SQL**: `SELECT status, COUNT(id) FROM tickets GROUP BY status`

```python
        # Average resolution time
        resolved_tickets = self.db.query(Ticket).filter(
            Ticket.closed_at.isnot(None)
        ).all()
        
        avg_resolution_hours = None
        if resolved_tickets:
            total_hours = sum(
                (t.closed_at - t.created_at).total_seconds() / 3600
                for t in resolved_tickets
            )
            avg_resolution_hours = total_hours / len(resolved_tickets)
```
- **Resolution time**: closed_at - created_at
- **Convert to hours**: For readability
- **Average**: Mean resolution time

---

### _log_event Method

```python
    def _log_event(
        self,
        ticket_id: str,
        event_type: str,
        old_value: Optional[str],
        new_value: Optional[str],
        performed_by: Optional[str]
    ):
        """Log ticket event for audit trail"""
        event = TicketEvent(
            ticket_id=ticket_id,
            event_type=event_type,
            old_value=old_value,
            new_value=new_value,
            performed_by=performed_by
        )
        self.db.add(event)
        self.db.commit()
```
- **Purpose**: Create audit trail
- **Every change logged**: Who, what, when
- **Compliance**: Required for enterprise apps

---

### MessageService Class

```python
class MessageService:
    """Service for message operations"""
    
    def get_ticket_messages(
        self,
        ticket_id: str,
        include_internal: bool = False
    ) -> List[Message]:
```
- **Purpose**: Get messages for a ticket
- **include_internal**: Show agent notes?

```python
        if not include_internal:
            query = query.filter(Message.is_internal == False)
```
- **Hide internal**: Unless explicitly requested
- **Security**: Customers shouldn't see agent notes

```python
        return query.order_by(Message.created_at.asc()).all()
```
- **Order**: Oldest first (chronological)
- **Chat display**: Messages in order

---

## Usage Examples

```python
from app.services.ticket_service import TicketService, MessageService

# Create ticket
service = TicketService(db)
ticket = service.create_ticket(
    ticket_data=TicketCreate(
        subject="VPN Not Working",
        description="Cannot connect since this morning..."
    ),
    user_id=current_user.id,
    ai_classification={
        "category": "IT",
        "confidence": 0.95,
        "priority": "High",
        "priority_score": 0.85
    }
)

# Assign to agent
service.assign_ticket(
    ticket_id=ticket.id,
    agent_user_id=agent.user_id,
    assigner_id=admin.id
)

# Add message
msg_service = MessageService(db)
msg_service.create_message(
    ticket_id=ticket.id,
    sender_id=agent.user_id,
    message_data=MessageCreate(content="I'll look into this"),
    sender_type="agent"
)

# Get stats
stats = service.get_ticket_stats()
print(f"Open tickets: {stats['open_tickets']}")
print(f"Avg resolution: {stats['avg_resolution_time_hours']} hours")
```
