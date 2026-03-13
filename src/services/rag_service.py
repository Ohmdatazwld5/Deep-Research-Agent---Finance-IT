"""
RAG (Retrieval-Augmented Generation) Service
Manages vector database for document storage and intelligent retrieval.
"""

from typing import List, Dict, Any, Optional
import os
from pathlib import Path
import hashlib
from datetime import datetime

import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer

from src.config.settings import get_settings
from src.utils.logger import get_logger


class VectorDBService:
    """Vector database service using ChromaDB"""
    
    def __init__(self):
        self.settings = get_settings()
        self.config = self.settings.vector_db
        self.logger = get_logger()
        
        # Initialize embedding model with device handling
        self.logger.info(f"Loading embedding model: {self.config.embedding_model}")
        try:
            import torch
            # Force CPU to avoid meta tensor issues
            device = 'cpu'
            self.embedding_model = SentenceTransformer(
                self.config.embedding_model,
                device=device
            )
            self.logger.debug(f"Embedding model loaded on device: {device}")
        except Exception as e:
            self.logger.warning(f"Error with device specification: {e}")
            # Fallback: load without device parameter
            self.embedding_model = SentenceTransformer(self.config.embedding_model)
        
        # Initialize ChromaDB with in-memory client (avoids tenant issues)
        persist_path = Path(self.config.chroma_persist_dir)
        persist_path.mkdir(parents=True, exist_ok=True)
        
        try:
            # Try PersistentClient first (newer API)
            self.client = chromadb.PersistentClient(
                path=str(persist_path),
                settings=Settings(anonymized_telemetry=False, allow_reset=True)
            )
        except Exception as e:
            self.logger.warning(f"PersistentClient failed: {e}, using EphemeralClient")
            # Fallback to ephemeral client
            self.client = chromadb.EphemeralClient(
                settings=Settings(anonymized_telemetry=False)
            )
        
        # Get or create collection
        self.collection = self.client.get_or_create_collection(
            name=self.config.chroma_collection_name,
            metadata={"description": "Financial research documents"}
        )
        
        self.logger.success(f"Vector DB initialized with collection: {self.config.chroma_collection_name}")
    
    def _generate_embedding(self, text: str) -> List[float]:
        """Generate embedding for text"""
        embedding = self.embedding_model.encode(text, convert_to_tensor=False)
        return embedding.tolist()
    
    def _generate_doc_id(self, content: str, source: str = "") -> str:
        """Generate unique document ID"""
        hash_input = f"{content[:500]}{source}".encode('utf-8')
        return hashlib.md5(hash_input).hexdigest()
    
    def _chunk_text(self, text: str) -> List[str]:
        """
        Split text into chunks with overlap.
        
        Args:
            text: Text to chunk
        
        Returns:
            List of text chunks
        """
        chunk_size = self.config.chunk_size
        overlap = self.config.chunk_overlap
        
        # Simple sentence-based chunking
        sentences = text.split('. ')
        chunks = []
        current_chunk = []
        current_length = 0
        
        for sentence in sentences:
            sentence_length = len(sentence)
            
            if current_length + sentence_length > chunk_size and current_chunk:
                # Save current chunk
                chunks.append('. '.join(current_chunk) + '.')
                
                # Start new chunk with overlap
                overlap_sentences = []
                overlap_length = 0
                for s in reversed(current_chunk):
                    if overlap_length + len(s) <= overlap:
                        overlap_sentences.insert(0, s)
                        overlap_length += len(s)
                    else:
                        break
                
                current_chunk = overlap_sentences
                current_length = overlap_length
            
            current_chunk.append(sentence)
            current_length += sentence_length
        
        # Add remaining chunk
        if current_chunk:
            chunks.append('. '.join(current_chunk) + '.')
        
        return chunks if chunks else [text]
    
    def add_document(
        self,
        content: str,
        metadata: Optional[Dict[str, Any]] = None,
        source: str = "",
        chunk: bool = True
    ) -> List[str]:
        """
        Add document to vector database.
        
        Args:
            content: Document content
            metadata: Document metadata
            source: Document source
            chunk: Whether to chunk the document
        
        Returns:
            List of document IDs
        """
        try:
            if metadata is None:
                metadata = {}
            
            metadata['source'] = source
            metadata['added_at'] = datetime.now().isoformat()
            
            # Chunk document if needed
            chunks = self._chunk_text(content) if chunk else [content]
            
            doc_ids = []
            documents = []
            embeddings = []
            metadatas = []
            
            for i, chunk_text in enumerate(chunks):
                doc_id = self._generate_doc_id(chunk_text, source) + f"_{i}"
                embedding = self._generate_embedding(chunk_text)
                
                chunk_metadata = metadata.copy()
                chunk_metadata['chunk_index'] = i
                chunk_metadata['total_chunks'] = len(chunks)
                
                doc_ids.append(doc_id)
                documents.append(chunk_text)
                embeddings.append(embedding)
                metadatas.append(chunk_metadata)
            
            # Add to collection
            self.collection.add(
                ids=doc_ids,
                documents=documents,
                embeddings=embeddings,
                metadatas=metadatas
            )
            
            # ChromaDB with persist_directory auto-saves to disk
            self.logger.debug(f"Added {len(chunks)} chunks from document to vector DB")
            return doc_ids
            
        except Exception as e:
            self.logger.error(f"Error adding document to vector DB: {str(e)}")
            return []
    
    def search(
        self,
        query: str,
        n_results: int = 5,
        filter_metadata: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        Search for relevant documents.
        
        Args:
            query: Search query
            n_results: Number of results to return
            filter_metadata: Metadata filters
        
        Returns:
            List of matching documents with metadata
        """
        try:
            query_embedding = self._generate_embedding(query)
            
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=n_results,
                where=filter_metadata
            )
            
            # Format results
            formatted_results = []
            if results and results['documents']:
                for i in range(len(results['documents'][0])):
                    formatted_results.append({
                        'id': results['ids'][0][i] if results['ids'] else None,
                        'content': results['documents'][0][i],
                        'metadata': results['metadatas'][0][i] if results['metadatas'] else {},
                        'distance': results['distances'][0][i] if results.get('distances') else None
                    })
            
            self.logger.debug(f"Vector search for '{query}' returned {len(formatted_results)} results")
            return formatted_results
            
        except Exception as e:
            self.logger.error(f"Error searching vector DB: {str(e)}")
            return []
    
    def delete_documents(self, doc_ids: List[str]) -> bool:
        """Delete documents by IDs"""
        try:
            self.collection.delete(ids=doc_ids)
            self.logger.debug(f"Deleted {len(doc_ids)} documents from vector DB")
            return True
        except Exception as e:
            self.logger.error(f"Error deleting documents: {str(e)}")
            return False
    
    def get_collection_stats(self) -> Dict[str, Any]:
        """Get collection statistics"""
        try:
            count = self.collection.count()
            return {
                'name': self.config.chroma_collection_name,
                'document_count': count,
                'embedding_model': self.config.embedding_model
            }
        except Exception as e:
            self.logger.error(f"Error getting collection stats: {str(e)}")
            return {}


class RAGService:
    """
    RAG Service for document ingestion and retrieval.
    Coordinates between vector DB and document processing.
    """
    
    def __init__(self):
        self.vector_db = VectorDBService()
        self.logger = get_logger()
    
    def ingest_text(
        self,
        text: str,
        source: str = "",
        metadata: Optional[Dict[str, Any]] = None
    ) -> bool:
        """
        Ingest text document into RAG system.
        
        Args:
            text: Document text
            source: Document source
            metadata: Additional metadata
        
        Returns:
            Success status
        """
        doc_ids = self.vector_db.add_document(
            content=text,
            source=source,
            metadata=metadata
        )
        return len(doc_ids) > 0
    
    def ingest_web_search_results(
        self,
        search_results: List[Dict[str, Any]]
    ) -> int:
        """
        Ingest web search results into RAG system.
        
        Args:
            search_results: List of search result dictionaries
        
        Returns:
            Number of documents ingested
        """
        ingested = 0
        for result in search_results:
            content = result.get('content', '')
            if content:
                metadata = {
                    'title': result.get('title', ''),
                    'url': result.get('url', ''),
                    'search_result': True
                }
                
                if self.ingest_text(
                    text=content,
                    source=result.get('url', ''),
                    metadata=metadata
                ):
                    ingested += 1
        
        self.logger.info(f"Ingested {ingested} search results into RAG system")
        return ingested
    
    def ingest_file(self, file_path: str) -> bool:
        """
        Ingest file into RAG system.
        
        Args:
            file_path: Path to file
        
        Returns:
            Success status
        """
        try:
            path = Path(file_path)
            
            if not path.exists():
                self.logger.error(f"File not found: {file_path}")
                return False
            
            # Read file based on extension
            if path.suffix.lower() == '.txt':
                with open(path, 'r', encoding='utf-8') as f:
                    text = f.read()
            elif path.suffix.lower() == '.pdf':
                from pypdf import PdfReader
                reader = PdfReader(path)
                text = '\n'.join([page.extract_text() for page in reader.pages])
            elif path.suffix.lower() in ['.doc', '.docx']:
                from docx import Document
                doc = Document(path)
                text = '\n'.join([para.text for para in doc.paragraphs])
            else:
                self.logger.warning(f"Unsupported file type: {path.suffix}")
                return False
            
            return self.ingest_text(
                text=text,
                source=str(path),
                metadata={'filename': path.name, 'file_type': path.suffix}
            )
            
        except Exception as e:
            self.logger.error(f"Error ingesting file {file_path}: {str(e)}")
            return False
    
    def retrieve_context(
        self,
        query: str,
        n_results: int = 5,
        filter_metadata: Optional[Dict[str, Any]] = None
    ) -> str:
        """
        Retrieve relevant context for a query.
        
        Args:
            query: Query string
            n_results: Number of results to retrieve
            filter_metadata: Metadata filters
        
        Returns:
            Concatenated relevant context
        """
        results = self.vector_db.search(
            query=query,
            n_results=n_results,
            filter_metadata=filter_metadata
        )
        
        # Combine results into context
        context_parts = []
        for i, result in enumerate(results):
            source = result['metadata'].get('source', 'Unknown')
            content = result['content']
            context_parts.append(f"[Source {i+1}: {source}]\n{content}\n")
        
        return '\n'.join(context_parts)
    
    def retrieve_documents(
        self,
        query: str,
        top_k: int = 5,
        filter_metadata: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        Retrieve relevant documents for a query.
        
        Args:
            query: Query string
            top_k: Number of documents to retrieve
            filter_metadata: Metadata filters
        
        Returns:
            List of document dictionaries with content, source, and score
        """
        results = self.vector_db.search(
            query=query,
            n_results=top_k,
            filter_metadata=filter_metadata
        )
        
        # Format for orchestrator with corrected similarity scores
        formatted = []
        for i, result in enumerate(results):
            distance = result.get('distance', 1.0)
            
            # Convert ChromaDB distance (0-2) to percentage similarity (0-100%)
            # Distance 0.0 = 100% similar, Distance 2.0 = 0% similar
            # Formula: (2 - distance) / 2 * 100 = percentage
            similarity_percent = max(0, min(100, (2.0 - distance) / 2.0 * 100))
            
            # Only include highly relevant results (>40% similarity / distance < 1.2)
            if distance < 1.2:
                formatted.append({
                    'content': result.get('content', ''),
                    'source': result.get('metadata', {}).get('source', 'Unknown'),
                    'score': round(similarity_percent, 2),  # 0-100% similarity score
                    'distance': round(distance, 3),  # Keep raw distance for debugging
                    'metadata': result.get('metadata', {})
                })
        
        return formatted
    
    def get_stats(self) -> Dict[str, Any]:
        """Get RAG system statistics"""
        return self.vector_db.get_collection_stats()


# Singleton instance
_rag_service: Optional[RAGService] = None


def get_rag_service() -> RAGService:
    """Get or create global RAG service instance"""
    global _rag_service
    if _rag_service is None:
        _rag_service = RAGService()
    return _rag_service
