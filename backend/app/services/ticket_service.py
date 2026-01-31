"""
Ticket Service - Business logic for ticket management
"""

from sqlalchemy.orm import Session
from sqlalchemy import or_, and_, func
from typing import Optional, List, Tuple
from datetime import datetime, timedelta
import json

from app.models.ticket import Ticket, Message, TicketEvent
from app.models.user import User
from app.schemas.ticket import TicketCreate, TicketUpdate, MessageCreate, TicketStatus
from app.core.config import settings


class TicketService:
    """Service class for ticket operations"""
    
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
        """Get paginated list of tickets"""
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
            search_filter = f"%{search}%"
            query = query.filter(
                or_(
                    Ticket.subject.ilike(search_filter),
                    Ticket.description.ilike(search_filter)
                )
            )
        
        # Order by priority and creation time
        query = query.order_by(
            Ticket.priority.desc(),
            Ticket.created_at.desc()
        )
        
        total = query.count()
        tickets = query.offset(skip).limit(limit).all()
        
        return tickets, total
    
    def get_user_tickets(self, user_id: str, skip: int = 0, limit: int = 20) -> Tuple[List[Ticket], int]:
        """Get tickets created by a user"""
        return self.get_tickets(skip=skip, limit=limit, created_by=user_id)
    
    def get_agent_queue(self, agent_user_id: str, skip: int = 0, limit: int = 20) -> Tuple[List[Ticket], int]:
        """Get tickets assigned to an agent"""
        query = self.db.query(Ticket).filter(
            Ticket.assigned_to == agent_user_id,
            Ticket.status.in_(['Open', 'In Progress', 'Waiting'])
        ).order_by(
            Ticket.priority.desc(),
            Ticket.created_at.asc()
        )
        
        total = query.count()
        tickets = query.offset(skip).limit(limit).all()
        
        return tickets, total
    
    def get_unassigned_tickets(self, category: Optional[str] = None) -> List[Ticket]:
        """Get unassigned tickets"""
        query = self.db.query(Ticket).filter(
            Ticket.assigned_to.is_(None),
            Ticket.status == 'Open'
        )
        
        if category:
            query = query.filter(Ticket.category == category)
        
        return query.order_by(Ticket.priority.desc(), Ticket.created_at.asc()).all()
    
    def create_ticket(
        self,
        ticket_data: TicketCreate,
        user_id: str,
        ai_classification: Optional[dict] = None
    ) -> Ticket:
        """Create a new ticket"""
        
        # Calculate SLA deadline based on priority
        priority = ticket_data.priority or 'Medium'
        if ai_classification and 'priority' in ai_classification:
            priority = ai_classification['priority']
        
        sla_hours = {
            'High': settings.SLA_HIGH_PRIORITY,
            'Medium': settings.SLA_MEDIUM_PRIORITY,
            'Low': settings.SLA_LOW_PRIORITY
        }
        sla_deadline = datetime.utcnow() + timedelta(hours=sla_hours.get(priority, 24))
        
        # Create ticket
        ticket = Ticket(
            subject=ticket_data.subject,
            description=ticket_data.description,
            category=ai_classification.get('category') if ai_classification else ticket_data.category,
            priority=priority,
            status='Open',
            created_by=user_id,
            classification_confidence=ai_classification.get('confidence') if ai_classification else None,
            priority_score=ai_classification.get('priority_score') if ai_classification else None,
            sla_deadline=sla_deadline
        )
        
        self.db.add(ticket)
        self.db.commit()
        self.db.refresh(ticket)
        
        # Create ticket event
        self._create_event(ticket.id, 'created', None, {
            'subject': ticket.subject,
            'category': ticket.category,
            'priority': ticket.priority
        }, user_id)
        
        return ticket
    
    def update_ticket(self, ticket_id: str, ticket_data: TicketUpdate, user_id: str) -> Optional[Ticket]:
        """Update ticket information"""
        ticket = self.get_by_id(ticket_id)
        if not ticket:
            return None
        
        old_values = {
            'status': ticket.status,
            'category': ticket.category,
            'priority': ticket.priority,
            'assigned_to': ticket.assigned_to
        }
        
        update_data = ticket_data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            if hasattr(value, 'value'):
                value = value.value
            setattr(ticket, field, value)
        
        ticket.updated_at = datetime.utcnow()
        
        # Track what changed
        new_values = {
            'status': ticket.status,
            'category': ticket.category,
            'priority': ticket.priority,
            'assigned_to': ticket.assigned_to
        }
        
        if old_values != new_values:
            self._create_event(ticket_id, 'updated', old_values, new_values, user_id)
        
        self.db.commit()
        self.db.refresh(ticket)
        
        return ticket
    
    def assign_ticket(self, ticket_id: str, agent_user_id: str, assigner_id: str) -> Optional[Ticket]:
        """Assign ticket to an agent"""
        ticket = self.get_by_id(ticket_id)
        if not ticket:
            return None
        
        old_assignee = ticket.assigned_to
        ticket.assigned_to = agent_user_id
        ticket.status = 'In Progress'
        ticket.updated_at = datetime.utcnow()
        
        self._create_event(ticket_id, 'assigned', {'assigned_to': old_assignee}, {
            'assigned_to': agent_user_id
        }, assigner_id)
        
        self.db.commit()
        self.db.refresh(ticket)
        
        return ticket
    
    def update_status(self, ticket_id: str, status: str, user_id: str) -> Optional[Ticket]:
        """Update ticket status"""
        ticket = self.get_by_id(ticket_id)
        if not ticket:
            return None
        
        old_status = ticket.status
        ticket.status = status
        ticket.updated_at = datetime.utcnow()
        
        if status in ['Resolved', 'Closed']:
            ticket.closed_at = datetime.utcnow()
        
        self._create_event(ticket_id, 'status_changed', {'status': old_status}, {
            'status': status
        }, user_id)
        
        self.db.commit()
        self.db.refresh(ticket)
        
        return ticket
    
    def close_ticket(self, ticket_id: str, user_id: str) -> Optional[Ticket]:
        """Close a ticket"""
        return self.update_status(ticket_id, 'Closed', user_id)
    
    def _create_event(self, ticket_id: str, event_type: str, old_value: dict, new_value: dict, user_id: str):
        """Create a ticket event for audit trail"""
        event = TicketEvent(
            ticket_id=ticket_id,
            event_type=event_type,
            old_value=json.dumps(old_value) if old_value else None,
            new_value=json.dumps(new_value) if new_value else None,
            performed_by=user_id
        )
        self.db.add(event)
    
    def get_ticket_stats(self) -> dict:
        """Get overall ticket statistics"""
        total = self.db.query(Ticket).count()
        
        by_status = {}
        status_counts = self.db.query(
            Ticket.status, func.count(Ticket.id)
        ).group_by(Ticket.status).all()
        for status, count in status_counts:
            by_status[status] = count
        
        by_category = {}
        category_counts = self.db.query(
            Ticket.category, func.count(Ticket.id)
        ).group_by(Ticket.category).all()
        for category, count in category_counts:
            by_category[category or 'Uncategorized'] = count
        
        by_priority = {}
        priority_counts = self.db.query(
            Ticket.priority, func.count(Ticket.id)
        ).group_by(Ticket.priority).all()
        for priority, count in priority_counts:
            by_priority[priority] = count
        
        return {
            'total_tickets': total,
            'open_tickets': by_status.get('Open', 0),
            'in_progress_tickets': by_status.get('In Progress', 0),
            'resolved_tickets': by_status.get('Resolved', 0),
            'closed_tickets': by_status.get('Closed', 0),
            'by_category': by_category,
            'by_priority': by_priority
        }


class MessageService:
    """Service class for message operations"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def get_ticket_messages(self, ticket_id: str, include_internal: bool = False) -> List[Message]:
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
        """Create a new message in a ticket"""
        message = Message(
            ticket_id=ticket_id,
            sender_id=sender_id,
            sender_type=sender_type,
            content=message_data.content,
            is_internal=message_data.is_internal
        )
        
        self.db.add(message)
        
        # Update ticket updated_at
        ticket = self.db.query(Ticket).filter(Ticket.id == ticket_id).first()
        if ticket:
            ticket.updated_at = datetime.utcnow()
        
        self.db.commit()
        self.db.refresh(message)
        
        return message
    
    def get_message_count(self, ticket_id: str) -> int:
        """Get message count for a ticket"""
        return self.db.query(Message).filter(
            Message.ticket_id == ticket_id,
            Message.is_internal == False
        ).count()
