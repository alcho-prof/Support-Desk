# Knowledge Base Model (knowledge_base.py)

## File: `backend/app/models/knowledge_base.py`

## Purpose
This module defines the SQLAlchemy ORM models for FAQ and Document entities used in the knowledge base system for self-service support.

---

## Complete Code

```python
"""
Knowledge Base Models - FAQs and Documents for RAG
"""

import uuid
from sqlalchemy import Column, String, Text, Boolean, DateTime, Integer, Float
from sqlalchemy.orm import relationship
from datetime import datetime

from app.db.base import Base, TimestampMixin


class FAQ(Base, TimestampMixin):
    """Frequently Asked Questions"""
    
    __tablename__ = "faqs"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    question = Column(Text, nullable=False)
    answer = Column(Text, nullable=False)
    category = Column(String(100), nullable=True)  # IT, HR, Facilities
    tags = Column(Text, nullable=True)  # JSON array as string for search
    view_count = Column(Integer, default=0)
    helpful_count = Column(Integer, default=0)
    not_helpful_count = Column(Integer, default=0)
    is_active = Column(Boolean, default=True)
    
    def __repr__(self):
        return f"<FAQ {self.id[:8]} - {self.question[:50]}>"


class Document(Base, TimestampMixin):
    """Knowledge base documents for RAG"""
    
    __tablename__ = "documents"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    title = Column(String(500), nullable=False)
    content = Column(Text, nullable=True)  # Full text content if available
    file_path = Column(String(1000), nullable=True)  # Path to original file
    category = Column(String(100), nullable=True)
    document_type = Column(String(50), nullable=True)  # pdf, docx, txt
    chunk_count = Column(Integer, default=0)  # Number of chunks in vector DB
    is_indexed = Column(Boolean, default=False)  # Whether embedded in ChromaDB
    last_indexed_at = Column(DateTime, nullable=True)
    is_active = Column(Boolean, default=True)
    
    def __repr__(self):
        return f"<Document {self.id[:8]} - {self.title[:50]}>"
```

---

## Line-by-Line Explanation

### FAQ Model

```python
class FAQ(Base, TimestampMixin):
    """Frequently Asked Questions"""
    
    __tablename__ = "faqs"
```
- **Purpose**: Store FAQ question-answer pairs
- **Table name**: `faqs`
- **Usage**: Self-service portal search

---

### FAQ Core Fields

```python
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
```
- **Primary key**: UUID for each FAQ
- **Reason for UUID**: Consistent with other models, works well with ChromaDB

```python
    question = Column(Text, nullable=False)
```
- **Purpose**: The FAQ question
- **Text type**: Can be long questions
- **Required**: Yes
- **Example**: "How do I reset my VPN password?"

```python
    answer = Column(Text, nullable=False)
```
- **Purpose**: The answer to the question
- **Text type**: Can be detailed with multiple paragraphs
- **Required**: Yes
- **Can contain**: Markdown formatting for rich display

```python
    category = Column(String(100), nullable=True)
```
- **Purpose**: Categorize FAQs by department
- **Values**: IT, HR, Facilities, etc.
- **Usage**: Filter FAQs by category in search
- **Optional**: Some FAQs may be general

```python
    tags = Column(Text, nullable=True)
```
- **Purpose**: Additional keywords for search
- **Format**: JSON array as string `["vpn", "password", "reset"]`
- **Why Text, not JSON**: Simpler for basic MySQL compatibility
- **Usage**: Improve search relevance

---

### FAQ Analytics Fields

```python
    view_count = Column(Integer, default=0)
```
- **Purpose**: Track how often FAQ is viewed
- **Default**: 0 (new FAQ)
- **Usage**: 
  - Show popular FAQs first
  - Identify gaps (low-view FAQs may need better titles)

```python
    helpful_count = Column(Integer, default=0)
```
- **Purpose**: Count of "Yes, this was helpful" clicks
- **Usage**: Quality metric for FAQ

```python
    not_helpful_count = Column(Integer, default=0)
```
- **Purpose**: Count of "No, this wasn't helpful" clicks
- **Usage**: Identify FAQs needing improvement
- **Alert**: High not_helpful_count → review FAQ content

```python
    is_active = Column(Boolean, default=True)
```
- **Purpose**: Enable/disable FAQ without deleting
- **Default**: True (active when created)
- **Usage**: Hide outdated or incorrect FAQs

---

### Document Model

```python
class Document(Base, TimestampMixin):
    """Knowledge base documents for RAG"""
    
    __tablename__ = "documents"
```
- **Purpose**: Store knowledge base document metadata
- **RAG**: Retrieval-Augmented Generation
- **Usage**: Source material for AI to answer questions

---

### Document Core Fields

```python
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
```
- **Purpose**: Unique document identifier
- **Used for**: Linking chunks in ChromaDB back to document

```python
    title = Column(String(500), nullable=False)
```
- **Purpose**: Document title
- **Length**: Up to 500 characters
- **Required**: Yes
- **Example**: "Employee VPN Setup Guide"

```python
    content = Column(Text, nullable=True)
```
- **Purpose**: Full text content if extracted
- **nullable=True**: May only have file_path
- **Usage**: Full-text search fallback

```python
    file_path = Column(String(1000), nullable=True)
```
- **Purpose**: Path to original document file
- **Format**: Local path or S3/cloud URL
- **Example**: "/storage/docs/vpn-guide.pdf"

```python
    category = Column(String(100), nullable=True)
```
- **Purpose**: Document category
- **Values**: Same as FAQ categories (IT, HR, etc.)
- **Usage**: Filter search by category

```python
    document_type = Column(String(50), nullable=True)
```
- **Purpose**: File type
- **Values**: "pdf", "docx", "txt", "md"
- **Usage**: Choose appropriate text extraction method

---

### Document Indexing Fields

```python
    chunk_count = Column(Integer, default=0)
```
- **Purpose**: Number of chunks created from document
- **What are chunks**: Document split into ~500 token pieces
- **Why chunks**: LLM context limits - can't send whole doc
- **Example**: 10-page PDF → 30 chunks

```python
    is_indexed = Column(Boolean, default=False)
```
- **Purpose**: Whether document is in vector database
- **Default**: False (needs processing)
- **True when**: Chunks are embedded in ChromaDB

```python
    last_indexed_at = Column(DateTime, nullable=True)
```
- **Purpose**: When document was last processed
- **Usage**: 
  - Know if re-indexing needed (content updated)
  - Debug indexing issues

```python
    is_active = Column(Boolean, default=True)
```
- **Purpose**: Enable/disable document without deleting
- **When False**: Excluded from search results
- **Usage**: Remove outdated docs without losing record

---

## RAG Pipeline Overview

```
┌──────────────┐     ┌───────────────┐     ┌────────────────┐
│   Document   │ --> │   Chunking    │ --> │    Embed &     │
│   Upload     │     │   (500 tok)   │     │  Store Vector  │
└──────────────┘     └───────────────┘     └────────────────┘
                                                    │
                                                    ▼
┌──────────────┐     ┌───────────────┐     ┌────────────────┐
│   Generate   │ <-- │    Rerank     │ <-- │ Vector Search  │
│    Answer    │     │   Top 3       │     │   Top 5        │
└──────────────┘     └───────────────┘     └────────────────┘
         │
         ▼
   Return answer 
   with source 
   citations
```

---

## Database Tables

```sql
CREATE TABLE faqs (
    id VARCHAR(36) PRIMARY KEY,
    question TEXT NOT NULL,
    answer TEXT NOT NULL,
    category VARCHAR(100),
    tags TEXT,
    view_count INTEGER DEFAULT 0,
    helpful_count INTEGER DEFAULT 0,
    not_helpful_count INTEGER DEFAULT 0,
    is_active BOOLEAN DEFAULT TRUE,
    created_at DATETIME NOT NULL,
    updated_at DATETIME NOT NULL
);

CREATE TABLE documents (
    id VARCHAR(36) PRIMARY KEY,
    title VARCHAR(500) NOT NULL,
    content TEXT,
    file_path VARCHAR(1000),
    category VARCHAR(100),
    document_type VARCHAR(50),
    chunk_count INTEGER DEFAULT 0,
    is_indexed BOOLEAN DEFAULT FALSE,
    last_indexed_at DATETIME,
    is_active BOOLEAN DEFAULT TRUE,
    created_at DATETIME NOT NULL,
    updated_at DATETIME NOT NULL
);
```

---

## Usage Examples

### Creating FAQs

```python
from app.models.knowledge_base import FAQ

# Create new FAQ
faq = FAQ(
    question="How do I reset my VPN password?",
    answer="""
    ## Steps to Reset VPN Password
    
    1. Open the VPN client
    2. Click "Forgot Password"
    3. Enter your employee email
    4. Check email for reset link
    5. Set new password
    
    If issues persist, create a support ticket.
    """,
    category="IT",
    tags='["vpn", "password", "reset"]'
)
db.add(faq)
db.commit()
```

### Creating Documents

```python
from app.models.knowledge_base import Document

# Create document record
doc = Document(
    title="Employee Handbook 2026",
    file_path="/storage/docs/employee-handbook-2026.pdf",
    category="HR",
    document_type="pdf"
)
db.add(doc)
db.commit()

# After processing (in Sprint 3)
doc.chunk_count = 45
doc.is_indexed = True
doc.last_indexed_at = datetime.utcnow()
db.commit()
```

### Tracking FAQ Feedback

```python
# User clicks "Yes, this was helpful"
faq = db.query(FAQ).filter(FAQ.id == faq_id).first()
faq.helpful_count += 1
db.commit()

# Calculate helpfulness ratio
if faq.view_count > 0:
    helpful_ratio = faq.helpful_count / faq.view_count
    print(f"Helpfulness: {helpful_ratio:.1%}")  # e.g., "Helpfulness: 85.0%"
```

---

## ChromaDB Integration

The Document model works with ChromaDB for vector search:

1. **Document uploaded** → Record created in `documents` table
2. **Text extracted** → PDF/DOCX converted to plain text
3. **Text chunked** → Split into ~500 token pieces
4. **Chunks embedded** → Sentence transformer creates vectors
5. **Vectors stored** → ChromaDB stores with doc_id metadata
6. **Document marked indexed** → `is_indexed = True`

```python
# Store chunks in ChromaDB (Sprint 3)
chromadb_service.add_document_chunks(
    doc_id=doc.id,
    chunks=[
        {"text": "Chapter 1: Getting Started...", "page_number": 1},
        {"text": "To access the VPN, first...", "page_number": 2},
        # ... more chunks
    ]
)

# Update document record
doc.chunk_count = 45
doc.is_indexed = True
doc.last_indexed_at = datetime.utcnow()
db.commit()
```
