"""
Knowledge Base Models - FAQs and Documents
"""

import uuid
from sqlalchemy import Column, String, Text, Boolean, Integer, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship
from datetime import datetime

from app.db.base import Base, TimestampMixin


class FAQ(Base, TimestampMixin):
    """Frequently Asked Questions"""
    
    __tablename__ = "faqs"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    question = Column(Text, nullable=False)
    answer = Column(Text, nullable=False)
    category = Column(String(100), nullable=True)  # IT, HR, Facilities, General
    keywords = Column(JSON)  # Array of keywords for matching
    view_count = Column(Integer, default=0)
    helpful_count = Column(Integer, default=0)
    not_helpful_count = Column(Integer, default=0)
    created_by = Column(String(36), ForeignKey('users.id'), nullable=True)
    is_active = Column(Boolean, default=True)
    
    @property
    def helpfulness_ratio(self) -> float:
        """Calculate helpfulness ratio"""
        total = self.helpful_count + self.not_helpful_count
        if total == 0:
            return 0.0
        return self.helpful_count / total
    
    def __repr__(self):
        return f"<FAQ {self.id[:8]} - {self.question[:50]}>"


class Document(Base):
    """Knowledge base documents"""
    
    __tablename__ = "documents"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    title = Column(String(500), nullable=False)
    file_path = Column(String(1000), nullable=False)  # S3/MinIO path
    file_type = Column(String(50), nullable=False)  # pdf, docx, txt
    category = Column(String(100), nullable=True)  # IT, HR, Facilities
    page_count = Column(Integer, nullable=True)
    chunk_count = Column(Integer, nullable=True)  # Number of chunks in vector DB
    uploaded_by = Column(String(36), ForeignKey('users.id'), nullable=True)
    uploaded_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    last_indexed_at = Column(DateTime, nullable=True)  # Last embedding generation
    is_active = Column(Boolean, default=True)
    
    def __repr__(self):
        return f"<Document {self.title}>"
