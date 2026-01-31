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
    
    def update_faq(self, faq_id: str, question: str, answer: str, category: Optional[str] = None):
        """Update FAQ in vector database"""
        embedding = self.generate_embedding(question)
        
        self._collections['faqs'].update(
            ids=[faq_id],
            embeddings=[embedding],
            metadatas=[{
                "question": question,
                "answer": answer,
                "category": category or "General"
            }],
            documents=[question]
        )
        
        logger.info(f"Updated FAQ {faq_id} in ChromaDB")
    
    def delete_faq(self, faq_id: str):
        """Delete FAQ from vector database"""
        self._collections['faqs'].delete(ids=[faq_id])
        logger.info(f"Deleted FAQ {faq_id} from ChromaDB")
    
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
    
    def delete_document_chunks(self, doc_id: str):
        """Delete all chunks for a document"""
        # Get all chunk IDs for this document
        results = self._collections['kb_chunks'].get(
            where={"doc_id": doc_id}
        )
        
        if results['ids']:
            self._collections['kb_chunks'].delete(ids=results['ids'])
            logger.info(f"Deleted {len(results['ids'])} chunks for document {doc_id}")
    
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
