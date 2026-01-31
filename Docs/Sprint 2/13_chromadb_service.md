# ChromaDB Service (chromadb_service.py)

## File: `backend/app/ai/chromadb_service.py`

## Purpose
This module provides integration with ChromaDB vector database for semantic search functionality. It handles FAQ embeddings, knowledge base document chunks, and ticket similarity search.

---

## Complete Code

```python
"""
ChromaDB Service - Vector database for semantic search
"""

import chromadb
from chromadb.config import Settings as ChromaSettings
from sentence_transformers import SentenceTransformer
from typing import List, Optional, Dict, Any
import logging

from app.core.config import settings

logger = logging.getLogger(__name__)


class ChromaDBService:
    """
    ChromaDB service for vector storage and semantic search.
    Used for FAQ embeddings and knowledge base document chunks.
    """
    
    def __init__(self):
        self.client = None
        self.embedding_model = None
        self._collections = {}
    
    def connect(self):
        """Initialize ChromaDB connection"""
        try:
            # Connect to ChromaDB server
            self.client = chromadb.HttpClient(
                host=settings.CHROMADB_HOST,
                port=settings.CHROMADB_PORT,
                settings=ChromaSettings(
                    anonymized_telemetry=False
                )
            )
            
            # Load embedding model
            self.embedding_model = SentenceTransformer(settings.EMBEDDING_MODEL)
            
            # Initialize collections
            self._init_collections()
            
            logger.info("✅ ChromaDB connected successfully")
            return True
            
        except Exception as e:
            logger.error(f"❌ ChromaDB connection failed: {e}")
            return False
    
    def _init_collections(self):
        """Initialize ChromaDB collections"""
        # FAQ embeddings collection
        self._collections['faqs'] = self.client.get_or_create_collection(
            name="faq_embeddings",
            metadata={"description": "FAQ question and answer embeddings"}
        )
        
        # Knowledge base chunks collection
        self._collections['kb_chunks'] = self.client.get_or_create_collection(
            name="kb_chunks",
            metadata={"description": "Knowledge base document chunks"}
        )
        
        # Ticket embeddings collection (for finding similar tickets)
        self._collections['tickets'] = self.client.get_or_create_collection(
            name="ticket_embeddings",
            metadata={"description": "Ticket description embeddings for similarity search"}
        )
    
    def generate_embedding(self, text: str) -> List[float]:
        """Generate embedding for text"""
        if not self.embedding_model:
            raise RuntimeError("Embedding model not initialized")
        
        embedding = self.embedding_model.encode(text)
        return embedding.tolist()
    
    def generate_embeddings(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings for multiple texts"""
        if not self.embedding_model:
            raise RuntimeError("Embedding model not initialized")
        
        embeddings = self.embedding_model.encode(texts)
        return embeddings.tolist()
    
    # ============== FAQ Operations ==============
    
    def add_faq(self, faq_id: str, question: str, answer: str, category: Optional[str] = None):
        """Add FAQ to vector database"""
        # Generate embedding for the question
        embedding = self.generate_embedding(question)
        
        self._collections['faqs'].add(
            ids=[faq_id],
            embeddings=[embedding],
            metadatas=[{
                "question": question,
                "answer": answer,
                "category": category or "General"
            }],
            documents=[question]
        )
        
        logger.info(f"Added FAQ {faq_id} to ChromaDB")
    
    def search_faqs(
        self,
        query: str,
        top_k: int = 5,
        category: Optional[str] = None,
        min_score: float = 0.5
    ) -> List[Dict[str, Any]]:
        """
        Search FAQs using semantic similarity.
        
        Returns list of matching FAQs with relevance scores.
        """
        query_embedding = self.generate_embedding(query)
        
        where_filter = None
        if category:
            where_filter = {"category": category}
        
        results = self._collections['faqs'].query(
            query_embeddings=[query_embedding],
            n_results=top_k,
            where=where_filter,
            include=["metadatas", "documents", "distances"]
        )
        
        # Process results
        faqs = []
        if results['ids'] and results['ids'][0]:
            for i, faq_id in enumerate(results['ids'][0]):
                # Convert distance to similarity score (cosine distance to similarity)
                distance = results['distances'][0][i] if results['distances'] else 0
                similarity = 1 - distance  # Assuming cosine distance
                
                if similarity >= min_score:
                    faqs.append({
                        "id": faq_id,
                        "question": results['metadatas'][0][i].get('question', ''),
                        "answer": results['metadatas'][0][i].get('answer', ''),
                        "category": results['metadatas'][0][i].get('category', ''),
                        "relevance_score": similarity
                    })
        
        return faqs
    
    # ============== Knowledge Base Operations ==============
    
    def add_document_chunks(
        self,
        doc_id: str,
        chunks: List[Dict[str, Any]]
    ):
        """
        Add document chunks to vector database.
        
        Each chunk should have: text, page_number, chunk_index
        """
        ids = []
        embeddings = []
        metadatas = []
        documents = []
        
        texts = [chunk['text'] for chunk in chunks]
        chunk_embeddings = self.generate_embeddings(texts)
        
        for i, chunk in enumerate(chunks):
            chunk_id = f"{doc_id}_chunk_{i}"
            ids.append(chunk_id)
            embeddings.append(chunk_embeddings[i])
            metadatas.append({
                "doc_id": doc_id,
                "page_number": chunk.get('page_number', 0),
                "chunk_index": i,
                "doc_title": chunk.get('doc_title', '')
            })
            documents.append(chunk['text'])
        
        self._collections['kb_chunks'].add(
            ids=ids,
            embeddings=embeddings,
            metadatas=metadatas,
            documents=documents
        )
        
        logger.info(f"Added {len(chunks)} chunks for document {doc_id}")
    
    def search_knowledge_base(
        self,
        query: str,
        top_k: int = 5,
        category: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Search knowledge base using semantic similarity.
        
        Returns matching document chunks with relevance scores.
        """
        query_embedding = self.generate_embedding(query)
        
        results = self._collections['kb_chunks'].query(
            query_embeddings=[query_embedding],
            n_results=top_k,
            include=["metadatas", "documents", "distances"]
        )
        
        chunks = []
        if results['ids'] and results['ids'][0]:
            for i, chunk_id in enumerate(results['ids'][0]):
                distance = results['distances'][0][i] if results['distances'] else 0
                similarity = 1 - distance
                
                chunks.append({
                    "chunk_id": chunk_id,
                    "doc_id": results['metadatas'][0][i].get('doc_id', ''),
                    "doc_title": results['metadatas'][0][i].get('doc_title', ''),
                    "page_number": results['metadatas'][0][i].get('page_number', 0),
                    "text": results['documents'][0][i] if results['documents'] else '',
                    "relevance_score": similarity
                })
        
        return chunks
    
    # ============== Ticket Similarity Operations ==============
    
    def add_ticket_embedding(
        self,
        ticket_id: str,
        subject: str,
        description: str,
        category: Optional[str] = None,
        status: Optional[str] = None
    ):
        """Add ticket embedding for similarity search"""
        text = f"{subject}. {description}"
        embedding = self.generate_embedding(text)
        
        self._collections['tickets'].add(
            ids=[ticket_id],
            embeddings=[embedding],
            metadatas=[{
                "subject": subject,
                "category": category or "Unknown",
                "status": status or "Open"
            }],
            documents=[text]
        )
    
    def find_similar_tickets(
        self,
        query: str,
        top_k: int = 5,
        exclude_id: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Find similar tickets based on description"""
        query_embedding = self.generate_embedding(query)
        
        results = self._collections['tickets'].query(
            query_embeddings=[query_embedding],
            n_results=top_k + (1 if exclude_id else 0),
            include=["metadatas", "distances"]
        )
        
        tickets = []
        if results['ids'] and results['ids'][0]:
            for i, ticket_id in enumerate(results['ids'][0]):
                if exclude_id and ticket_id == exclude_id:
                    continue
                
                distance = results['distances'][0][i] if results['distances'] else 0
                similarity = 1 - distance
                
                tickets.append({
                    "ticket_id": ticket_id,
                    "subject": results['metadatas'][0][i].get('subject', ''),
                    "category": results['metadatas'][0][i].get('category', ''),
                    "status": results['metadatas'][0][i].get('status', ''),
                    "similarity_score": similarity
                })
                
                if len(tickets) >= top_k:
                    break
        
        return tickets


# Global ChromaDB service instance
chromadb_service = ChromaDBService()


def get_chromadb() -> ChromaDBService:
    """Get ChromaDB service instance"""
    return chromadb_service
```

---

## Line-by-Line Explanation

### Imports Section

```python
import chromadb
from chromadb.config import Settings as ChromaSettings
```
- **chromadb**: Vector database client library
- **ChromaSettings**: Configuration for ChromaDB connection

```python
from sentence_transformers import SentenceTransformer
```
- **SentenceTransformer**: Library for generating text embeddings
- **Model used**: all-MiniLM-L6-v2 (fast, accurate)

```python
from typing import List, Optional, Dict, Any
import logging
```
- **Type hints**: For code clarity
- **logging**: Track operations and errors

---

### ChromaDBService Class

```python
class ChromaDBService:
    """
    ChromaDB service for vector storage and semantic search.
    Used for FAQ embeddings and knowledge base document chunks.
    """
    
    def __init__(self):
        self.client = None
        self.embedding_model = None
        self._collections = {}
```
- **Purpose**: Manage ChromaDB operations
- **client**: ChromaDB connection
- **embedding_model**: Sentence transformer for text → vectors
- **_collections**: Dictionary of vector collections

---

### connect Method

```python
    def connect(self):
        """Initialize ChromaDB connection"""
        try:
            self.client = chromadb.HttpClient(
                host=settings.CHROMADB_HOST,
                port=settings.CHROMADB_PORT,
                settings=ChromaSettings(
                    anonymized_telemetry=False
                )
            )
```
- **HttpClient**: Connect to remote ChromaDB server
- **Host/Port**: From settings (localhost:8000)
- **Telemetry off**: Privacy setting

```python
            self.embedding_model = SentenceTransformer(settings.EMBEDDING_MODEL)
```
- **Load model**: all-MiniLM-L6-v2
- **Downloads**: ~100MB on first load
- **Fast**: ~14ms per embedding

```python
            self._init_collections()
            
            logger.info("✅ ChromaDB connected successfully")
            return True
            
        except Exception as e:
            logger.error(f"❌ ChromaDB connection failed: {e}")
            return False
```
- **Init collections**: Create if not exist
- **Error handling**: Log but don't crash

---

### _init_collections Method

```python
    def _init_collections(self):
        """Initialize ChromaDB collections"""
        self._collections['faqs'] = self.client.get_or_create_collection(
            name="faq_embeddings",
            metadata={"description": "FAQ question and answer embeddings"}
        )
```
- **Collection**: Like a table for vectors
- **get_or_create**: Create if doesn't exist
- **metadata**: Description for documentation

```python
        self._collections['kb_chunks'] = self.client.get_or_create_collection(
            name="kb_chunks",
            metadata={"description": "Knowledge base document chunks"}
        )
```
- **kb_chunks**: Document pieces for RAG
- **Why chunks**: Documents too long for LLM context

```python
        self._collections['tickets'] = self.client.get_or_create_collection(
            name="ticket_embeddings",
            metadata={"description": "Ticket description embeddings for similarity search"}
        )
```
- **tickets**: For finding similar issues
- **Use case**: "Have you seen similar tickets?"

---

### generate_embedding Method

```python
    def generate_embedding(self, text: str) -> List[float]:
        """Generate embedding for text"""
        if not self.embedding_model:
            raise RuntimeError("Embedding model not initialized")
        
        embedding = self.embedding_model.encode(text)
        return embedding.tolist()
```
- **Purpose**: Convert text to vector
- **Input**: Any text string
- **Output**: List of 384 floats
- **Example**: "How to reset password?" → [0.023, -0.081, ...]

---

### add_faq Method

```python
    def add_faq(self, faq_id: str, question: str, answer: str, category: Optional[str] = None):
        """Add FAQ to vector database"""
        embedding = self.generate_embedding(question)
```
- **Embed question**: Not answer (search by question)
- **faq_id**: Links back to MySQL record

```python
        self._collections['faqs'].add(
            ids=[faq_id],
            embeddings=[embedding],
            metadatas=[{
                "question": question,
                "answer": answer,
                "category": category or "General"
            }],
            documents=[question]
        )
```
- **ids**: Unique identifier for each entry
- **embeddings**: Vector representation
- **metadatas**: Additional info (answer, category)
- **documents**: Original text (optional, for debugging)

---

### search_faqs Method

```python
    def search_faqs(
        self,
        query: str,
        top_k: int = 5,
        category: Optional[str] = None,
        min_score: float = 0.5
    ) -> List[Dict[str, Any]]:
```
- **query**: User's search text
- **top_k**: Number of results to return
- **category**: Optional filter
- **min_score**: Minimum similarity threshold

```python
        query_embedding = self.generate_embedding(query)
        
        where_filter = None
        if category:
            where_filter = {"category": category}
```
- **Embed query**: Same model as stored FAQs
- **Filter**: Optional category restriction

```python
        results = self._collections['faqs'].query(
            query_embeddings=[query_embedding],
            n_results=top_k,
            where=where_filter,
            include=["metadatas", "documents", "distances"]
        )
```
- **query()**: Semantic search
- **n_results**: Return top K
- **include**: What data to return
- **distances**: How far from query (lower = more similar)

```python
        faqs = []
        if results['ids'] and results['ids'][0]:
            for i, faq_id in enumerate(results['ids'][0]):
                distance = results['distances'][0][i] if results['distances'] else 0
                similarity = 1 - distance  # Convert distance to similarity
                
                if similarity >= min_score:
                    faqs.append({
                        "id": faq_id,
                        "question": results['metadatas'][0][i].get('question', ''),
                        "answer": results['metadatas'][0][i].get('answer', ''),
                        "category": results['metadatas'][0][i].get('category', ''),
                        "relevance_score": similarity
                    })
        
        return faqs
```
- **Convert distance**: ChromaDB returns distance (0 = identical)
- **Similarity**: 1 - distance (1 = identical)
- **Filter low scores**: Only return good matches
- **Return**: List of matching FAQs with scores

---

### add_document_chunks Method

```python
    def add_document_chunks(
        self,
        doc_id: str,
        chunks: List[Dict[str, Any]]
    ):
        """
        Add document chunks to vector database.
        
        Each chunk should have: text, page_number, chunk_index
        """
```
- **Purpose**: Store document pieces for RAG
- **doc_id**: Links chunks to document in MySQL
- **chunks**: List of text pieces (~500 tokens each)

```python
        texts = [chunk['text'] for chunk in chunks]
        chunk_embeddings = self.generate_embeddings(texts)
```
- **Batch embedding**: More efficient than one at a time
- **generate_embeddings**: Plural, handles list

```python
        for i, chunk in enumerate(chunks):
            chunk_id = f"{doc_id}_chunk_{i}"
            ids.append(chunk_id)
            embeddings.append(chunk_embeddings[i])
            metadatas.append({
                "doc_id": doc_id,
                "page_number": chunk.get('page_number', 0),
                "chunk_index": i,
                "doc_title": chunk.get('doc_title', '')
            })
            documents.append(chunk['text'])
```
- **chunk_id**: Unique ID per chunk
- **metadata**: Link back to source
- **page_number**: Which page in document

---

### find_similar_tickets Method

```python
    def find_similar_tickets(
        self,
        query: str,
        top_k: int = 5,
        exclude_id: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Find similar tickets based on description"""
```
- **Purpose**: Find tickets with similar issues
- **Use case**: "Similar tickets" section
- **exclude_id**: Don't return current ticket

```python
        results = self._collections['tickets'].query(
            query_embeddings=[query_embedding],
            n_results=top_k + (1 if exclude_id else 0),  # Get extra in case we exclude
            include=["metadatas", "distances"]
        )
```
- **Extra result**: In case we exclude self
- **Query by embedding**: Semantic similarity

```python
        tickets = []
        if results['ids'] and results['ids'][0]:
            for i, ticket_id in enumerate(results['ids'][0]):
                if exclude_id and ticket_id == exclude_id:
                    continue  # Skip self
```
- **Skip excluded**: Don't return current ticket
- **Continue**: Move to next result

---

### Global Instance

```python
chromadb_service = ChromaDBService()


def get_chromadb() -> ChromaDBService:
    """Get ChromaDB service instance"""
    return chromadb_service
```
- **Singleton**: One instance for whole app
- **get_chromadb()**: Dependency for FastAPI

---

## Usage Examples

### Search FAQs
```python
from app.ai.chromadb_service import chromadb_service

# Connect on startup
chromadb_service.connect()

# Add FAQs
chromadb_service.add_faq(
    faq_id="faq-001",
    question="How do I reset my password?",
    answer="Go to Settings > Security > Reset Password...",
    category="IT"
)

# Search
results = chromadb_service.search_faqs(
    query="forgot my password",
    top_k=3
)
# Returns:
# [
#   {"id": "faq-001", "question": "How do I reset...", "relevance_score": 0.89},
#   ...
# ]
```

### RAG Pipeline
```python
# 1. Add document chunks
chunks = [
    {"text": "To request time off, submit form HR-101...", "page_number": 1},
    {"text": "Emergency leave requires manager approval...", "page_number": 2},
]
chromadb_service.add_document_chunks("doc-001", chunks)

# 2. Search for answer
results = chromadb_service.search_knowledge_base(
    query="how to take time off"
)

# 3. Use top chunks as context for LLM
context = "\n".join([r['text'] for r in results[:3]])
# Pass context + question to LLM for answer
```

### Similar Tickets
```python
# When creating ticket, find similar
similar = chromadb_service.find_similar_tickets(
    query="VPN not connecting after Windows update",
    top_k=5
)
# Agent sees: "Similar tickets: #123, #456, #789..."
```
