"""
Knowledge Base Schemas - FAQs and Documents
"""

from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


# ============== FAQ Schemas ==============

class FAQBase(BaseModel):
    """Base FAQ schema"""
    question: str = Field(..., min_length=10)
    answer: str = Field(..., min_length=10)
    category: Optional[str] = None
    keywords: Optional[List[str]] = []


class FAQCreate(FAQBase):
    """Schema for creating a FAQ"""
    pass


class FAQUpdate(BaseModel):
    """Schema for updating a FAQ"""
    question: Optional[str] = Field(None, min_length=10)
    answer: Optional[str] = Field(None, min_length=10)
    category: Optional[str] = None
    keywords: Optional[List[str]] = None
    is_active: Optional[bool] = None


class FAQResponse(FAQBase):
    """Schema for FAQ response"""
    id: str
    view_count: int
    helpful_count: int
    not_helpful_count: int
    helpfulness_ratio: float
    is_active: bool
    created_by: Optional[str]
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class FAQListResponse(BaseModel):
    """Paginated list of FAQs"""
    faqs: List[FAQResponse]
    total: int
    page: int
    per_page: int


class FAQSearchResult(BaseModel):
    """FAQ search result with relevance score"""
    faq: FAQResponse
    relevance_score: float
    matched_keywords: List[str] = []


class FAQSearchResponse(BaseModel):
    """FAQ search results"""
    query: str
    results: List[FAQSearchResult]
    search_type: str  # "semantic" or "keyword"


class FAQFeedback(BaseModel):
    """FAQ helpfulness feedback"""
    helpful: bool


# ============== Document Schemas ==============

class DocumentBase(BaseModel):
    """Base document schema"""
    title: str = Field(..., min_length=3, max_length=500)
    category: Optional[str] = None


class DocumentCreate(DocumentBase):
    """Schema for document upload metadata"""
    pass


class DocumentResponse(DocumentBase):
    """Schema for document response"""
    id: str
    file_path: str
    file_type: str
    page_count: Optional[int]
    chunk_count: Optional[int]
    uploaded_by: Optional[str]
    uploaded_at: datetime
    last_indexed_at: Optional[datetime]
    is_active: bool
    
    class Config:
        from_attributes = True


class DocumentListResponse(BaseModel):
    """Paginated list of documents"""
    documents: List[DocumentResponse]
    total: int
    page: int
    per_page: int


# ============== RAG Schemas ==============

class RAGSearchQuery(BaseModel):
    """RAG search query"""
    query: str = Field(..., min_length=3)
    category: Optional[str] = None
    top_k: int = Field(default=5, ge=1, le=20)


class RAGChunk(BaseModel):
    """RAG document chunk"""
    document_id: str
    document_title: str
    chunk_text: str
    page_number: Optional[int]
    relevance_score: float


class RAGSearchResponse(BaseModel):
    """RAG search response"""
    query: str
    answer: str
    sources: List[RAGChunk]
    confidence: float
