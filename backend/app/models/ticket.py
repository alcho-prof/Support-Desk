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
