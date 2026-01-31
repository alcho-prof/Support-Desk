"""
Models Package - Export all models
"""

from app.models.user import User, Role, Agent
from app.models.ticket import Ticket, Message, TicketEvent, Attachment
from app.models.knowledge_base import FAQ, Document

__all__ = [
    "User",
    "Role", 
    "Agent",
    "Ticket",
    "Message",
    "TicketEvent",
    "Attachment",
    "FAQ",
    "Document",
]
