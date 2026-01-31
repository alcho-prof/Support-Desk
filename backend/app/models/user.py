"""
User Model - Employees, Clients, Agents, and Admins
"""

import uuid
from sqlalchemy import Column, String, Boolean, Enum, DateTime, JSON
from sqlalchemy.orm import relationship
from datetime import datetime

from app.db.base import Base, TimestampMixin


class User(Base, TimestampMixin):
    """User model for all system users"""
    
    __tablename__ = "users"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    user_type = Column(
        Enum('employee', 'client', 'agent', 'admin', name='user_type_enum'),
        nullable=False
    )
    department = Column(String(100), nullable=True)  # For employees
    company_name = Column(String(255), nullable=True)  # For clients
    is_active = Column(Boolean, default=True)
    
    # Relationships
    created_tickets = relationship("Ticket", back_populates="creator", foreign_keys="Ticket.created_by")
    assigned_tickets = relationship("Ticket", back_populates="assignee", foreign_keys="Ticket.assigned_to")
    messages = relationship("Message", back_populates="sender")
    agent_profile = relationship("Agent", back_populates="user", uselist=False)
    
    @property
    def full_name(self) -> str:
        return f"{self.first_name} {self.last_name}"
    
    def __repr__(self):
        return f"<User {self.email} ({self.user_type})>"


class Role(Base, TimestampMixin):
    """Role model for permission management"""
    
    __tablename__ = "roles"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(50), unique=True, nullable=False)
    permissions = Column(JSON)
    
    def __repr__(self):
        return f"<Role {self.name}>"


class Agent(Base, TimestampMixin):
    """Agent-specific profile data"""
    
    __tablename__ = "agents"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String(36), nullable=False, unique=True)
    agent_category = Column(
        Enum('IT', 'HR', 'Facilities', 'General', name='agent_category_enum'),
        nullable=False
    )
    specializations = Column(JSON)  # Array of specializations
    max_concurrent_tickets = Column(String(10), default="10")
    current_status = Column(
        Enum('online', 'busy', 'away', 'offline', name='agent_status_enum'),
        default='offline'
    )
    
    # Relationships
    user = relationship("User", back_populates="agent_profile", foreign_keys=[user_id])
    
    def __repr__(self):
        return f"<Agent {self.user_id} ({self.agent_category})>"
