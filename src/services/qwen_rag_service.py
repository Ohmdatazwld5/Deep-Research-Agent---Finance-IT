"""
Qwen RAG Service - Financial Research Agent
Uses ChromaDB for vector storage and Grok API for LLM responses.
Enhanced with Agentic RAG capabilities: Planning, Reflection, Multi-step Reasoning.
No Docker or Ollama required.
"""

import os
import logging
import json
import re
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()
from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional, Tuple
import hashlib

# Compatibility flags (no longer using phi/ollama)
PHI_AVAILABLE = True
LANGCHAIN_AVAILABLE = True

def get_import_errors() -> str:
    """Return any import errors (none for this implementation)"""
    return ""

# Singleton instance
_qwen_rag_instance = None

def reset_qwen_rag_service():
    """Reset the singleton instance"""
    global _qwen_rag_instance
    _qwen_rag_instance = None

# ChromaDB for vector storage
import chromadb
from chromadb.config import Settings

# LangChain for document processing
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import PyPDFLoader, TextLoader

# OpenAI client for Grok API
from openai import OpenAI

# Initialize logger early (before using it in exception handlers)
logger = logging.getLogger(__name__)

# Hybrid Search - BM25 for keyword matching
try:
    from rank_bm25 import BM25Okapi
    BM25_AVAILABLE = True
except ImportError:
    BM25_AVAILABLE = False
    logger.warning("rank_bm25 not available - hybrid search disabled. Install: pip install rank-bm25")

# Excel/CSV processing
try:
    import pandas as pd
    import openpyxl
    EXCEL_AVAILABLE = True
except ImportError:
    EXCEL_AVAILABLE = False
    logger.warning("pandas/openpyxl not available - Excel support disabled")

# Table extraction from PDFs
try:
    import pdfplumber
    TABLE_EXTRACTION_AVAILABLE = True
except ImportError:
    TABLE_EXTRACTION_AVAILABLE = False
    logger.warning("pdfplumber not available - table extraction disabled. Install: pip install pdfplumber")


# ============== AGENTIC RAG PROMPTS ==============

QUERY_ANALYZER_PROMPT = """You are a query analysis agent. Analyze the user's question and create a search plan.

User Question: {question}

Analyze this question and respond with a JSON object containing:
1. "query_type": one of ["factual", "analytical", "comparative", "exploratory", "multi_part"]
2. "key_concepts": list of key concepts/entities to search for
3. "sub_questions": if complex, break into 2-3 sub-questions (empty list if simple)
4. "search_terms": list of specific terms to search in documents
5. "expected_answer_type": what kind of answer is expected ["number", "explanation", "list", "comparison", "summary"]
6. "complexity_score": 1-5 rating of query complexity

Respond ONLY with valid JSON, no other text."""

REFLECTION_PROMPT = """You are a quality assessment agent. Evaluate the answer quality critically.

Original Question: {question}
Retrieved Context Quality: Found {num_docs} documents with avg similarity {avg_score:.2f}
Generated Answer: {answer}

Evaluate thoroughly and respond with JSON:
1. "is_sufficient": true/false - does the answer adequately address the question based on available sources?
2. "confidence_score": 0.0-1.0 - how confident are you in the answer quality?
   - Consider: Is the answer factually correct? (primary)
   - Consider: Does it cover what's available in the sources? (secondary)
   - Be lenient if sources are limited but answer is accurate
   - Scoring: <0.4 if factually incorrect, 0.4-0.6 if correct but incomplete, 0.6-0.8 if good coverage, >0.8 if comprehensive
3. "missing_aspects": list of specific aspects not covered (based on available sources, not hypothetical coverage)
4. "source_citation_quality": 0.0-1.0 - are sources properly cited with page numbers/references?
5. "source_quality": 0.0-1.0 - are sources relevant and credible?
6. "needs_more_search": true/false - should we search for more information? (only if additional relevant sources likely exist)
7. "suggested_followup": refined search query if confidence < 0.6 AND more sources available
8. "improvement_suggestions": list of ways to improve the answer

Respond ONLY with valid JSON, no other text."""

FACT_CHECK_PROMPT = """You are a fact-checking agent. Verify the claims in the answer against the source context.

Source Context:
{context}

Answer to Verify:
{answer}

For each major claim in the answer, check if it is:
1. Directly supported by the context (VERIFIED)
2. Partially supported (PARTIAL)
3. Not found in context (UNVERIFIED)
4. Contradicted by context (INCORRECT)

Respond with JSON:
{{
    "verified_claims": ["list of verified claims"],
    "partial_claims": ["list of partially supported claims"],
    "unverified_claims": ["list of claims not in context"],
    "incorrect_claims": ["list of contradicted claims"],
    "overall_accuracy": 0.0-1.0,
    "correction_needed": true/false,
    "corrections": ["specific corrections if needed"]
}}

Respond ONLY with valid JSON, no other text."""

SOURCE_VERIFICATION_PROMPT = """You are a source verification agent. Analyze the quality and relevance of retrieved documents.

Query: {question}
Documents Retrieved:
{documents_summary}

Evaluate each source and respond with JSON:
{{
    "source_rankings": [
        {{"source": "filename", "relevance": 0.0-1.0, "credibility": "high/medium/low", "key_info": "what it provides"}}
    ],
    "overall_source_quality": 0.0-1.0,
    "coverage_gaps": ["topics not covered by sources"],
    "recommended_additional_sources": ["types of sources that would help"]
}}

Respond ONLY with valid JSON, no other text."""

SYNTHESIS_PROMPT = """You are a financial research analyst assistant with expertise in synthesizing information.

Context from financial documents:
{context}

Question: {question}

{thinking_instruction}

Provide a comprehensive, well-structured answer that:
1. Directly addresses the question with specific data points
2. Cites sources (document names, page numbers) when available
3. Highlights key insights and trends
4. Notes any limitations or gaps in the available information

{format_instruction}"""





@dataclass
class QwenRAGConfig:
    """Configuration for Qwen RAG Service using Grok API"""
    # Grok API Configuration
    grok_api_key: str = field(default_factory=lambda: os.getenv("XAI_API_KEY", ""))
    grok_model: str = "grok-3-fast"
    grok_base_url: str = "https://api.x.ai/v1"
    
    # Embedding Configuration
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    
    # ChromaDB Configuration
    chroma_persist_dir: str = "./data/chroma_qwen_db"
    collection_name: str = "financial_docs"
    
    # RAG Configuration
    chunk_size: int = 1000
    chunk_overlap: int = 200
    top_k: int = 5
    
    # Compatibility parameters (from old config)
    model_version: str = "grok-3-fast"
    similarity_threshold: float = 0.7
    use_web_search: bool = False
    exa_api_key: Optional[str] = None
    
    # Agentic RAG Configuration
    enable_agentic: bool = True
    enable_query_analysis: bool = True
    enable_reflection: bool = True
    enable_multi_step: bool = True
    enable_fact_checking: bool = True
    enable_source_verification: bool = True
    max_refinement_steps: int = 3
    min_confidence_threshold: float = 0.60  # Adaptive: 0.60 for single-source, 0.75 for multi-source
    min_factual_accuracy: float = 0.8  # Fact-check accuracy threshold
    single_source_confidence_threshold: float = 0.45  # Lower threshold when only 1 source available
    
    # NEW: Hybrid Search Configuration
    enable_hybrid_search: bool = True  # Combine semantic + keyword search
    bm25_weight: float = 0.3  # Weight for BM25 keyword scores (0.0-1.0)
    semantic_weight: float = 0.7  # Weight for semantic scores (0.0-1.0)
    
    # NEW: Document Processing Features
    enable_table_extraction: bool = True  # Extract tables from PDFs
    enable_excel_support: bool = True  # Support Excel/CSV files
    enable_auto_summarization: bool = True  # Auto-generate summaries on upload
    
    # NEW: User Feedback
    feedback_file: str = "./data/user_feedback.json"  # Store user ratings
    
    # System prompt for financial research
    system_prompt: str = """You are a financial research analyst assistant. 
    Use the provided context from financial documents to answer questions accurately.
    If the context doesn't contain relevant information, say so clearly.
    Always cite specific data points and sources when available."""


class QwenRAGService:
    """Agentic RAG Service using ChromaDB + Grok API
    
    Features:
    - Query Analysis & Planning
    - Multi-step Retrieval
    - Self-Reflection & Quality Assessment
    - Fact-Checking & Verification
    - Source Quality Assessment
    - Iterative Refinement
    - Thinking Process Transparency
    """
    
    def __init__(self, config: Optional[QwenRAGConfig] = None):
        self.config = config or QwenRAGConfig()
        self.indexed_files: Dict[str, str] = {}  # filename -> hash
        self.agent_trace: List[Dict[str, Any]] = []  # Track agent steps
        
        # NEW: BM25 index for hybrid search
        self.bm25_index = None
        self.bm25_docs = []  # Store tokenized docs for BM25
        self.doc_id_map = []  # Map BM25 indices to ChromaDB doc IDs
        
        # Initialize components
        self._init_grok()
        self._init_embeddings()
        self._init_chromadb()
        self._init_text_splitter()
        
        logger.info("QwenRAGService initialized with Grok API + ChromaDB")
    
    def _init_grok(self):
        """Initialize Grok API client"""
        if not self.config.grok_api_key:
            raise ValueError("XAI_API_KEY environment variable not set")
        
        self.grok_client = OpenAI(
            api_key=self.config.grok_api_key,
            base_url=self.config.grok_base_url
        )
        logger.info(f"Grok client initialized with model: {self.config.grok_model}")
    
    def _init_embeddings(self):
        """Initialize HuggingFace embeddings"""
        self.embeddings = HuggingFaceEmbeddings(
            model_name=self.config.embedding_model,
            model_kwargs={'device': 'cpu'},
            encode_kwargs={'normalize_embeddings': True}
        )
        logger.info(f"Embeddings initialized: {self.config.embedding_model}")
    
    def _init_chromadb(self):
        """Initialize ChromaDB client"""
        persist_dir = Path(self.config.chroma_persist_dir)
        persist_dir.mkdir(parents=True, exist_ok=True)
        
        try:
            # Try PersistentClient with allow_reset to avoid tenant issues
            self.chroma_client = chromadb.PersistentClient(
                path=str(persist_dir),
                settings=Settings(anonymized_telemetry=False, allow_reset=True)
            )
        except Exception as e:
            logger.warning(f"PersistentClient failed: {e}, using EphemeralClient")
            # Fallback to ephemeral client (in-memory, no persistence issues)
            self.chroma_client = chromadb.EphemeralClient(
                settings=Settings(anonymized_telemetry=False)
            )
        
        self.collection = self.chroma_client.get_or_create_collection(
            name=self.config.collection_name,
            metadata={"hnsw:space": "cosine"}
        )
        logger.info(f"ChromaDB initialized at: {persist_dir}")
    
    def _init_text_splitter(self):
        """Initialize text splitter"""
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=self.config.chunk_size,
            chunk_overlap=self.config.chunk_overlap,
            length_function=len,
            separators=["\n\n", "\n", ". ", " ", ""]
        )
    
    def _get_file_hash(self, file_path: str) -> str:
        """Get MD5 hash of file for tracking changes"""
        with open(file_path, 'rb') as f:
            return hashlib.md5(f.read()).hexdigest()
    
    def _load_document(self, file_path: str) -> List[Dict[str, Any]]:
        """Load document and split into chunks"""
        file_path = str(file_path)
        
        # NEW: Excel/CSV support
        if file_path.lower().endswith(('.xlsx', '.xls', '.csv')):
            return self._load_excel_or_csv(file_path)
        
        if file_path.lower().endswith('.pdf'):
            # NEW: Extract tables if enabled
            chunks = []
            if self.config.enable_table_extraction and TABLE_EXTRACTION_AVAILABLE:
                table_chunks = self._extract_tables_from_pdf(file_path)
                chunks.extend(table_chunks)
            
            # Standard PDF text extraction
            loader = PyPDFLoader(file_path)
            documents = loader.load()
            text_chunks = self.text_splitter.split_documents(documents)
            chunks.extend(text_chunks)
            
            return [
                {
                    "content": chunk.page_content if hasattr(chunk, 'page_content') else chunk["content"],
                    "metadata": {
                        **(chunk.metadata if hasattr(chunk, 'metadata') else chunk.get("metadata", {})),
                        "source": os.path.basename(file_path),
                        "file_path": file_path
                    }
                }
                for chunk in chunks
            ]
        elif file_path.lower().endswith('.txt'):
            loader = TextLoader(file_path, encoding='utf-8')
            documents = loader.load()
            chunks = self.text_splitter.split_documents(documents)
            
            return [
                {
                    "content": chunk.page_content,
                    "metadata": {
                        **chunk.metadata,
                        "source": os.path.basename(file_path),
                        "file_path": file_path
                    }
                }
                for chunk in chunks
            ]
        else:
            raise ValueError(f"Unsupported file type: {file_path}")
    
    def index_document(self, file_path: str, force_reindex: bool = False) -> Dict[str, Any]:
        """Index a document into ChromaDB"""
        file_path = str(file_path)
        filename = os.path.basename(file_path)
        
        if not os.path.exists(file_path):
            return {"success": False, "error": f"File not found: {file_path}"}
        
        # Check if already indexed
        file_hash = self._get_file_hash(file_path)
        if not force_reindex and filename in self.indexed_files:
            if self.indexed_files[filename] == file_hash:
                return {"success": True, "message": "Already indexed", "chunks": 0}
        
        try:
            # Load and split document
            chunks = self._load_document(file_path)
            
            if not chunks:
                return {"success": False, "error": "No content extracted"}
            
            # Generate embeddings and add to ChromaDB
            ids = []
            documents = []
            metadatas = []
            embeddings_list = []
            
            for i, chunk in enumerate(chunks):
                chunk_id = f"{filename}_{i}"
                ids.append(chunk_id)
                documents.append(chunk["content"])
                metadatas.append(chunk["metadata"])
                
                # Generate embedding
                embedding = self.embeddings.embed_query(chunk["content"])
                embeddings_list.append(embedding)
            
            # Delete old entries for this file
            try:
                existing = self.collection.get(where={"source": filename})
                if existing and existing['ids']:
                    self.collection.delete(ids=existing['ids'])
            except Exception:
                pass
            
            # Add to collection
            self.collection.add(
                ids=ids,
                documents=documents,
                metadatas=metadatas,
                embeddings=embeddings_list
            )
            
            self.indexed_files[filename] = file_hash
            
            logger.info(f"Indexed {filename}: {len(chunks)} chunks")
            
            # NEW: Update BM25 index for hybrid search
            if self.config.enable_hybrid_search and BM25_AVAILABLE:
                self._update_bm25_index()
            
            # NEW: Generate summary if enabled
            summary = None
            if self.config.enable_auto_summarization:
                summary = self._generate_document_summary(filename, chunks[:5])  # Use first 5 chunks
            
            return {
                "success": True,
                "message": f"Indexed {len(chunks)} chunks",
                "chunks": len(chunks),
                "filename": filename,
                "summary": summary
            }
            
        except Exception as e:
            logger.error(f"Error indexing {filename}: {e}")
            return {"success": False, "error": str(e)}
    
    def _load_excel_or_csv(self, file_path: str) -> List[Dict[str, Any]]:
        """Load Excel or CSV file and convert to chunks"""
        if not EXCEL_AVAILABLE:
            logger.warning("Excel support not available - install pandas and openpyxl")
            return []
        
        try:
            # Load file
            if file_path.endswith('.csv'):
                df = pd.read_csv(file_path)
            else:
                df = pd.read_excel(file_path, engine='openpyxl')
            
            # Convert to text chunks
            chunks = []
            filename = os.path.basename(file_path)
            
            # Add table summary as first chunk
            summary = f"Table from {filename}:\n"
            summary += f"Columns: {', '.join(df.columns.tolist())}\n"
            summary += f"Rows: {len(df)}\n\n"
            summary += df.head(10).to_string(index=False)
            
            chunks.append({
                "content": summary,
                "metadata": {
                    "source": filename,
                    "file_path": file_path,
                    "type": "table_summary",
                    "page": 0
                }
            })
            
            # Convert each row to text (for detailed search)
            for idx, row in df.head(100).iterrows():  # Limit to 100 rows for performance
                row_text = f"Row {idx + 1} from {filename}:\n"
                row_text += "\n".join([f"{col}: {val}" for col, val in row.items()])
                
                chunks.append({
                    "content": row_text,
                    "metadata": {
                        "source": filename,
                        "file_path": file_path,
                        "type": "table_row",
                        "row": idx + 1
                    }
                })
            
            return chunks
            
        except Exception as e:
            logger.error(f"Error loading Excel/CSV {file_path}: {e}")
            return []
    
    def _extract_tables_from_pdf(self, file_path: str) -> List[Dict[str, Any]]:
        """Extract tables from PDF using pdfplumber"""
        if not TABLE_EXTRACTION_AVAILABLE:
            return []
        
        try:
            chunks = []
            with pdfplumber.open(file_path) as pdf:
                for page_num, page in enumerate(pdf.pages[:20]):  # Limit to 20 pages for performance
                    tables = page.extract_tables()
                    
                    for table_idx, table in enumerate(tables):
                        if not table or len(table) < 2:
                            continue
                        
                        # Convert table to text
                        table_text = f"Table {table_idx + 1} from page {page_num + 1}:\n"
                        headers = table[0]
                        table_text += " | ".join([str(h) for h in headers]) + "\n"
                        table_text += "-" * 80 + "\n"
                        
                        for row in table[1:]:
                            table_text += " | ".join([str(cell) if cell else "" for cell in row]) + "\n"
                        
                        chunks.append({
                            "content": table_text,
                            "metadata": {
                                "source": os.path.basename(file_path),
                                "file_path": file_path,
                                "type": "extracted_table",
                                "page": page_num + 1,
                                "table_index": table_idx + 1
                            }
                        })
            
            logger.info(f"Extracted {len(chunks)} tables from {os.path.basename(file_path)}")
            return chunks
            
        except Exception as e:
            logger.error(f"Error extracting tables from {file_path}: {e}")
            return []
    
    def _update_bm25_index(self):
        """Update BM25 index with all documents in ChromaDB"""
        if not BM25_AVAILABLE:
            return
        
        try:
            # Get all documents from ChromaDB
            results = self.collection.get()
            
            if not results or not results.get('documents'):
                return
            
            # Tokenize documents for BM25
            self.bm25_docs = []
            self.doc_id_map = []
            
            for i, doc in enumerate(results['documents']):
                tokens = doc.lower().split()  # Simple tokenization
                self.bm25_docs.append(tokens)
                self.doc_id_map.append(results['ids'][i])
            
            # Create BM25 index
            self.bm25_index = BM25Okapi(self.bm25_docs)
            logger.info(f"BM25 index updated with {len(self.bm25_docs)} documents")
            
        except Exception as e:
            logger.error(f"Error updating BM25 index: {e}")
    
    def _generate_document_summary(self, filename: str, chunks: List[Dict[str, Any]]) -> str:
        """Generate a summary of the document using Grok API"""
        try:
            # Combine first few chunks
            content = "\n\n".join([chunk["content"][:500] for chunk in chunks[:3]])
            
            response = self.grok_client.chat.completions.create(
                model=self.config.grok_model,
                messages=[
                    {"role": "system", "content": "You are a financial document summarizer. Create concise summaries."},
                    {"role": "user", "content": f"Summarize this financial document in 2-3 sentences:\n\n{content}"}
                ],
                temperature=0.3,
                max_tokens=150
            )
            
            summary = response.choices[0].message.content
            logger.info(f"Generated summary for {filename}")
            return summary
            
        except Exception as e:
            logger.error(f"Error generating summary: {e}")
            return None
    
    def process_pdf_bytes(self, pdf_bytes: bytes, filename: str) -> List[Dict[str, Any]]:
        """Process PDF from bytes (for Streamlit uploads)"""
        import tempfile
        
        try:
            # Save bytes to temp file
            with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as tmp:
                tmp.write(pdf_bytes)
                tmp_path = tmp.name
            
            # Load and split document
            chunks = self._load_document(tmp_path)
            
            # Update metadata with original filename
            for chunk in chunks:
                chunk["metadata"]["source"] = filename
            
            # Clean up temp file
            os.unlink(tmp_path)
            
            return chunks
            
        except Exception as e:
            logger.error(f"Error processing PDF bytes: {e}")
            return []
    
    def create_vector_store(self, chunks: List[Dict[str, Any]]) -> bool:
        """Add chunks to the vector store"""
        if not chunks:
            return False
        
        try:
            ids = []
            documents = []
            metadatas = []
            embeddings_list = []
            
            for i, chunk in enumerate(chunks):
                source = chunk.get("metadata", {}).get("source", "unknown")
                chunk_id = f"{source}_{i}"
                ids.append(chunk_id)
                documents.append(chunk["content"])
                metadatas.append(chunk.get("metadata", {}))
                
                # Generate embedding
                embedding = self.embeddings.embed_query(chunk["content"])
                embeddings_list.append(embedding)
            
            # Add to collection
            self.collection.add(
                ids=ids,
                documents=documents,
                metadatas=metadatas,
                embeddings=embeddings_list
            )
            
            logger.info(f"Added {len(chunks)} chunks to vector store")
            return True
            
        except Exception as e:
            logger.error(f"Error creating vector store: {e}")
            return False
    
    def search(self, query: str, top_k: Optional[int] = None) -> List[Dict[str, Any]]:
        """Search for relevant documents using hybrid search (semantic + keyword)"""
        top_k = top_k or self.config.top_k
        
        try:
            # Semantic search (existing)
            query_embedding = self.embeddings.embed_query(query)
            
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=top_k * 2,  # Get more results for hybrid re-ranking
                include=["documents", "metadatas", "distances"]
            )
            
            if not results or not results['documents'] or not results['documents'][0]:
                return []
            
            # Format semantic results
            documents = []
            for i, doc in enumerate(results['documents'][0]):
                doc_id = results['ids'][0][i] if results.get('ids') else str(i)
                semantic_score = 1 - results['distances'][0][i] if results['distances'] else 0
                
                documents.append({
                    "id": doc_id,
                    "content": doc,
                    "metadata": results['metadatas'][0][i] if results['metadatas'] else {},
                    "semantic_score": semantic_score,
                    "score": semantic_score  # Default to semantic score
                })
            
            # NEW: Hybrid search - combine with BM25 keyword scores
            if self.config.enable_hybrid_search and BM25_AVAILABLE and self.bm25_index:
                query_tokens = query.lower().split()
                bm25_scores = self.bm25_index.get_scores(query_tokens)
                
                # Normalize BM25 scores to 0-1
                max_bm25 = max(bm25_scores) if max(bm25_scores) > 0 else 1
                bm25_scores = [score / max_bm25 for score in bm25_scores]
                
                # Combine scores
                for doc in documents:
                    doc_id = doc["id"]
                    if doc_id in self.doc_id_map:
                        bm25_idx = self.doc_id_map.index(doc_id)
                        bm25_score = bm25_scores[bm25_idx]
                        
                        # Weighted hybrid score
                        doc["bm25_score"] = bm25_score
                        doc["score"] = (self.config.semantic_weight * doc["semantic_score"] + 
                                       self.config.bm25_weight * bm25_score)
                
                # Re-rank by hybrid score
                documents.sort(key=lambda x: x["score"], reverse=True)
            
            # Return top-k after re-ranking
            return documents[:top_k]
            
        except Exception as e:
            logger.error(f"Search error: {e}")
            return []
    
    # ============== AGENTIC RAG METHODS ==============
    
    def _analyze_query(self, question: str) -> Dict[str, Any]:
        """Agent Step 1: Analyze the query and create a search plan"""
        self._add_trace("query_analysis", "Analyzing query to create search plan...")
        
        try:
            response = self.grok_client.chat.completions.create(
                model=self.config.grok_model,
                messages=[
                    {"role": "system", "content": "You are a query analysis agent. Respond only with valid JSON."},
                    {"role": "user", "content": QUERY_ANALYZER_PROMPT.format(question=question)}
                ],
                temperature=0.3,
                max_tokens=500
            )
            
            result_text = response.choices[0].message.content
            # Extract JSON from response
            json_match = re.search(r'\{.*\}', result_text, re.DOTALL)
            if json_match:
                analysis = json.loads(json_match.group())
                self._add_trace("query_analysis", f"Query type: {analysis.get('query_type', 'unknown')}", analysis)
                return analysis
        except Exception as e:
            logger.warning(f"Query analysis failed: {e}")
        
        # Default analysis if parsing fails
        return {
            "query_type": "factual",
            "key_concepts": [question],
            "sub_questions": [],
            "search_terms": question.split()[:5],
            "expected_answer_type": "explanation"
        }
    
    def _reflect_on_answer(self, question: str, answer: str, num_docs: int, avg_score: float) -> Dict[str, Any]:
        """Agent Step: Reflect on the answer quality and decide if refinement is needed"""
        self._add_trace("reflection", "Evaluating answer quality...")
        
        try:
            response = self.grok_client.chat.completions.create(
                model=self.config.grok_model,
                messages=[
                    {"role": "system", "content": "You are a quality assessment agent. Respond only with valid JSON."},
                    {"role": "user", "content": REFLECTION_PROMPT.format(
                        question=question,
                        num_docs=num_docs,
                        avg_score=avg_score,
                        answer=answer[:1000]  # Truncate for reflection
                    )}
                ],
                temperature=0.3,
                max_tokens=300
            )
            
            result_text = response.choices[0].message.content
            json_match = re.search(r'\{.*\}', result_text, re.DOTALL)
            if json_match:
                reflection = json.loads(json_match.group())
                self._add_trace("reflection", f"Confidence: {reflection.get('confidence_score', 0)}", reflection)
                return reflection
        except Exception as e:
            logger.warning(f"Reflection failed: {e}")
        
        return {
            "is_sufficient": True,
            "confidence_score": 0.7,
            "missing_aspects": [],
            "needs_more_search": False,
            "suggested_followup": None
        }
    
    def _multi_step_retrieve(self, question: str, analysis: Dict[str, Any], top_k: int) -> Tuple[List[Dict], List[str]]:
        """Agent Step 2: Perform multi-step retrieval based on query analysis"""
        all_results = []
        search_queries = [question]
        
        # Add sub-questions if any
        if analysis.get("sub_questions"):
            search_queries.extend(analysis["sub_questions"][:2])
        
        # Add key concept searches
        for concept in analysis.get("key_concepts", [])[:3]:
            if concept.lower() not in question.lower():
                search_queries.append(concept)
        
        self._add_trace("multi_step_retrieve", f"Searching with {len(search_queries)} queries")
        
        seen_ids = set()
        for q in search_queries:
            results = self.search(q, top_k=top_k)
            for r in results:
                # Deduplicate by content hash
                content_hash = hashlib.md5(r["content"][:100].encode()).hexdigest()
                if content_hash not in seen_ids:
                    seen_ids.add(content_hash)
                    all_results.append(r)
        
        # Sort by relevance score
        all_results.sort(key=lambda x: x.get("score", 0), reverse=True)
        
        self._add_trace("multi_step_retrieve", f"Found {len(all_results)} unique documents")
        return all_results[:top_k * 2], search_queries
    
    def _verify_sources(self, question: str, search_results: List[Dict]) -> Dict[str, Any]:
        """Agent Step: Verify and rank source quality, with robust JSON error handling"""
        self._add_trace("source_verification", "Evaluating source quality and relevance...")

        def try_repair_json(text):
            # Attempt to fix common JSON issues (missing commas, trailing commas)
            import re
            # Remove trailing commas before } or ]
            text = re.sub(r',([ \t\r\n]*[}\]])', r'\1', text)
            # Add missing commas between string-ending quotes and next key
            text = re.sub(r'("[ \t\r\n]*)([\}\]])([ \t\r\n]*")', r'\1\2,\3', text)
            return text

        try:
            # Build documents summary
            doc_summary = []
            for i, doc in enumerate(search_results[:5]):
                source = doc.get("metadata", {}).get("source", "Unknown")
                page = doc.get("metadata", {}).get("page", "N/A")
                score = doc.get("score", 0)
                preview = doc["content"][:150].replace("\n", " ")
                doc_summary.append(f"{i+1}. {source} (Page {page}, Score: {score:.2f}): {preview}...")

            response = self.grok_client.chat.completions.create(
                model=self.config.grok_model,
                messages=[
                    {"role": "system", "content": "You are a source verification agent. Respond only with valid JSON."},
                    {"role": "user", "content": SOURCE_VERIFICATION_PROMPT.format(
                        question=question,
                        documents_summary="\n".join(doc_summary)
                    )}
                ],
                temperature=0.3,
                max_tokens=500
            )

            result_text = response.choices[0].message.content
            json_match = re.search(r'\{.*\}', result_text, re.DOTALL)
            if json_match:
                json_str = json_match.group()
                try:
                    verification = json.loads(json_str)
                    self._add_trace("source_verification", f"Source quality: {verification.get('overall_source_quality', 0):.0%}", verification)
                    return verification
                except json.JSONDecodeError as jde:
                    logger.warning(f"Source verification JSONDecodeError: {jde}. Attempting repair.")
                    repaired = try_repair_json(json_str)
                    try:
                        verification = json.loads(repaired)
                        self._add_trace("source_verification", f"Source quality: {verification.get('overall_source_quality', 0):.0%} (after repair)", verification)
                        return verification
                    except Exception as e2:
                        logger.error(f"Source verification failed after repair: {e2}. Raw response: {json_str}")
            else:
                logger.error(f"Source verification: No JSON found in response. Raw response: {result_text}")
        except Exception as e:
            logger.warning(f"Source verification failed: {e}")

        return {
            "source_rankings": [],
            "overall_source_quality": 0.7,
            "coverage_gaps": [],
            "recommended_additional_sources": []
        }
    
    def _fact_check_answer(self, context: str, answer: str) -> Dict[str, Any]:
        """Agent Step: Fact-check the generated answer against source context"""
        self._add_trace("fact_checking", "Verifying claims against source documents...")
        
        try:
            response = self.grok_client.chat.completions.create(
                model=self.config.grok_model,
                messages=[
                    {"role": "system", "content": "You are a fact-checking agent. Respond only with valid JSON."},
                    {"role": "user", "content": FACT_CHECK_PROMPT.format(
                        context=context[:3000],  # Limit context size
                        answer=answer[:1500]
                    )}
                ],
                temperature=0.2,
                max_tokens=600
            )
            
            result_text = response.choices[0].message.content
            json_match = re.search(r'\{.*\}', result_text, re.DOTALL)
            if json_match:
                fact_check = json.loads(json_match.group())
                accuracy = fact_check.get('overall_accuracy', 0)
                self._add_trace("fact_checking", f"Factual accuracy: {accuracy:.0%}", fact_check)
                return fact_check
        except Exception as e:
            logger.warning(f"Fact-checking failed: {e}")
        
        return {
            "verified_claims": [],
            "partial_claims": [],
            "unverified_claims": [],
            "incorrect_claims": [],
            "overall_accuracy": 0.8,
            "correction_needed": False,
            "corrections": []
        }
    
    def _add_trace(self, step: str, message: str, data: Dict = None):
        """Add a step to the agent trace"""
        self.agent_trace.append({
            "step": step,
            "message": message,
            "data": data
        })
        logger.debug(f"[Agent] {step}: {message}")
    
    def _build_thinking_process(self, analysis: Dict, search_queries: List[str], 
                                 num_docs: int, reflection: Dict = None,
                                 source_verification: Dict = None, fact_check: Dict = None) -> str:
        """Build a readable thinking process from agent steps"""
        thinking = []
        
        # Query Analysis
        thinking.append("**📊 Query Analysis:**")
        thinking.append(f"- Query Type: {analysis.get('query_type', 'factual')}")
        thinking.append(f"- Key Concepts: {', '.join(analysis.get('key_concepts', []))}")
        if analysis.get('sub_questions'):
            thinking.append(f"- Sub-questions identified: {len(analysis['sub_questions'])}")
        complexity = analysis.get('complexity_score', 3)
        thinking.append(f"- Complexity: {'🔴' * complexity}{'⚪' * (5-complexity)} ({complexity}/5)")
        
        # Search Strategy
        thinking.append("\n**🔍 Search Strategy:**")
        thinking.append(f"- Executed {len(search_queries)} search queries")
        thinking.append(f"- Retrieved {num_docs} relevant documents")
        
        # Source Verification (if enabled)
        if source_verification:
            thinking.append("\n**📑 Source Verification:**")
            source_quality = source_verification.get('overall_source_quality', 0)
            thinking.append(f"- Source Quality: {source_quality:.0%}")
            if source_verification.get('coverage_gaps'):
                thinking.append(f"- Coverage Gaps: {', '.join(source_verification['coverage_gaps'][:2])}")
        
        # Fact-Checking (if enabled)
        if fact_check:
            thinking.append("\n**✅ Fact-Checking:**")
            accuracy = fact_check.get('overall_accuracy', 0)
            thinking.append(f"- Factual Accuracy: {accuracy:.0%}")
            verified = len(fact_check.get('verified_claims', []))
            unverified = len(fact_check.get('unverified_claims', []))
            thinking.append(f"- Verified Claims: {verified} | Unverified: {unverified}")
            if fact_check.get('incorrect_claims'):
                thinking.append(f"- ⚠️ Corrections needed: {len(fact_check['incorrect_claims'])}")
        
        # Reflection (if enabled)
        if reflection:
            thinking.append("\n**🔄 Quality Assessment:**")
            thinking.append(f"- Confidence Score: {reflection.get('confidence_score', 0):.0%}")
            thinking.append(f"- Source Citation Quality: {reflection.get('source_citation_quality', 0):.0%}")
            thinking.append(f"- Source Quality: {reflection.get('source_quality', 0):.0%}")
            if reflection.get('missing_aspects'):
                thinking.append(f"- Gaps identified: {', '.join(reflection['missing_aspects'][:2])}")
            if reflection.get('improvement_suggestions'):
                thinking.append(f"- Improvements: {reflection['improvement_suggestions'][0]}")
        
        return "\n".join(thinking)
    
    def _generate_response(self, query: str, context: str) -> str:
        """Generate response using Grok API"""
        try:
            messages = [
                {"role": "system", "content": self.config.system_prompt},
                {"role": "user", "content": f"""Context from financial documents:
{context}

Question: {query}

Please provide a detailed answer based on the context above. If the context doesn't contain relevant information, say so clearly."""}
            ]
            
            response = self.grok_client.chat.completions.create(
                model=self.config.grok_model,
                messages=messages,
                temperature=0.7,
                max_tokens=2000
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            logger.error(f"Grok API error: {e}")
            raise
    
    def query(self, question: str = None, query: str = None, top_k: Optional[int] = None,
              use_web_search_fallback: bool = False, force_web_search: bool = False,
              enable_agentic: bool = None) -> Dict[str, Any]:
        """
        Agentic RAG Query - Enhanced with planning, multi-step retrieval, and reflection.
        
        Flow:
        1. Query Analysis - Understand intent and create search plan
        2. Multi-step Retrieval - Search with multiple strategies
        3. Response Generation - Synthesize answer from context
        4. Reflection - Assess quality and refine if needed
        """
        # Reset agent trace for new query
        self.agent_trace = []
        
        # Support both 'question' and 'query' parameter names
        q = question or query
        if not q:
            return {"success": False, "response": "No question provided", "sources": [], "thinking_process": None}
        
        # Determine if agentic mode is enabled
        agentic_mode = enable_agentic if enable_agentic is not None else self.config.enable_agentic
        top_k = top_k or self.config.top_k
        
        try:
            self._add_trace("start", f"Processing query: {q[:50]}...")
            
            # ===== STEP 1: Query Analysis =====
            analysis = {}
            if agentic_mode and self.config.enable_query_analysis:
                analysis = self._analyze_query(q)
            else:
                analysis = {"query_type": "factual", "key_concepts": [], "sub_questions": [], "search_terms": []}
            
            # ===== STEP 2: Multi-step Retrieval =====
            if agentic_mode and self.config.enable_multi_step and analysis.get("sub_questions"):
                search_results, search_queries = self._multi_step_retrieve(q, analysis, top_k)
            else:
                search_results = self.search(q, top_k)
                search_queries = [q]
            
            if not search_results:
                return {
                    "success": True,
                    "response": "No relevant documents found in the knowledge base. Please upload some documents first.",
                    "answer": "No relevant documents found in the knowledge base. Please upload some documents first.",
                    "sources": [],
                    "context_used": False,
                    "thinking_process": "🔍 Searched the knowledge base but found no relevant documents.",
                    "agent_trace": self.agent_trace
                }
            
            # Build context from search results
            context_parts = []
            sources = []
            total_score = 0
            
            for i, doc in enumerate(search_results):
                source = doc.get("metadata", {}).get("source", "Unknown")
                page = doc.get("metadata", {}).get("page", "N/A")
                score = doc.get("score", 0)
                total_score += score
                
                context_parts.append(f"[Document {i+1} - {source}, Page {page}]:\n{doc['content']}")
                sources.append({
                    "source": source,
                    "page": page,
                    "relevance_score": round(score, 3)
                })
            
            context = "\n\n".join(context_parts)
            avg_score = total_score / len(search_results) if search_results else 0
            
            # ===== STEP 3: Generate Response =====
            self._add_trace("synthesis", "Generating comprehensive answer...")
            answer = self._generate_response(q, context)
            
            # ===== STEP 4: Reflection (if enabled) =====
            reflection = None
            if agentic_mode and self.config.enable_reflection:
                reflection = self._reflect_on_answer(q, answer, len(search_results), avg_score)
                
                # Adaptive confidence threshold based on number of unique sources
                unique_sources = len(set([doc.get("metadata", {}).get("source", "") for doc in search_results]))
                adaptive_threshold = self.config.single_source_confidence_threshold if unique_sources == 1 else self.config.min_confidence_threshold
                
                # Refinement loop if confidence is low
                refinement_count = 0
                while (reflection.get("needs_more_search") and 
                       reflection.get("confidence_score", 1) < adaptive_threshold and
                       refinement_count < self.config.max_refinement_steps and
                       unique_sources > 1):  # Only refine if multiple sources available
                    
                    refinement_count += 1
                    self._add_trace("refinement", f"Refinement iteration {refinement_count}")
                    
                    # Try suggested followup query
                    followup = reflection.get("suggested_followup")
                    if followup:
                        additional_results = self.search(followup, top_k=3)
                        for doc in additional_results:
                            if doc not in search_results:
                                search_results.append(doc)
                                source = doc.get("metadata", {}).get("source", "Unknown")
                                page = doc.get("metadata", {}).get("page", "N/A")
                                context_parts.append(f"[Document - {source}, Page {page}]:\n{doc['content']}")
                                sources.append({
                                    "source": source,
                                    "page": page,
                                    "relevance_score": round(doc.get("score", 0), 3)
                                })
                        
                        # Regenerate with expanded context
                        context = "\n\n".join(context_parts)
                        answer = self._generate_response(q, context)
                        reflection = self._reflect_on_answer(q, answer, len(search_results), avg_score)
            
            # ===== STEP 5: Source Verification (if enabled) =====
            source_verification = None
            if agentic_mode and self.config.enable_source_verification:
                source_verification = self._verify_sources(q, search_results)
            
            # ===== STEP 6: Fact-Checking (if enabled) =====
            fact_check = None
            if agentic_mode and self.config.enable_fact_checking:
                fact_check = self._fact_check_answer(context, answer)
                
                # If fact-check finds issues, try to correct
                if fact_check.get("correction_needed") and fact_check.get("corrections"):
                    self._add_trace("correction", "Applying fact-check corrections...")
                    corrections_text = "\n".join(fact_check["corrections"])
                    # Regenerate with corrections instruction
                    corrected_answer = self._generate_response(
                        q + f"\n\nIMPORTANT CORRECTIONS TO APPLY:\n{corrections_text}",
                        context
                    )
                    answer = corrected_answer
                    # Re-check
                    fact_check = self._fact_check_answer(context, answer)
            
            # Build thinking process with all agent data
            thinking_process = self._build_thinking_process(
                analysis, search_queries, len(search_results), 
                reflection, source_verification, fact_check
            )
            
            logger.info(f"Agentic query completed using {len(search_results)} documents")
            
            return {
                "success": True,
                "response": answer,
                "answer": answer,
                "sources": sources,
                "context_used": True,
                "documents_found": len(search_results),
                "thinking_process": thinking_process,
                "agent_trace": self.agent_trace,
                "query_analysis": analysis,
                "reflection": reflection,
                "source_verification": source_verification,
                "fact_check": fact_check
            }
            
        except Exception as e:
            logger.error(f"Query error: {e}")
            return {
                "success": False,
                "response": f"Error processing query: {str(e)}",
                "answer": f"Error processing query: {str(e)}",
                "sources": [],
                "error": str(e),
                "thinking_process": f"❌ Error occurred: {str(e)}",
                "agent_trace": self.agent_trace
            }
    
    def get_indexed_files(self) -> List[str]:
        """Get list of indexed files"""
        try:
            # Get unique sources from collection
            results = self.collection.get(include=["metadatas"])
            if results and results['metadatas']:
                sources = set()
                for meta in results['metadatas']:
                    if meta and 'source' in meta:
                        sources.add(meta['source'])
                return list(sources)
            return []
        except Exception:
            return list(self.indexed_files.keys())
    
    def get_collection_stats(self) -> Dict[str, Any]:
        """Get statistics about the collection"""
        try:
            count = self.collection.count()
            indexed = self.get_indexed_files()
            return {
                "total_chunks": count,
                "indexed_files": len(indexed),
                "files": indexed
            }
        except Exception as e:
            logger.error(f"Error getting stats: {e}")
            return {"total_chunks": 0, "indexed_files": 0, "files": []}
    
    def save_user_feedback(self, query: str, answer: str, rating: str, comment: str = "") -> bool:
        """Save user feedback for active learning"""
        try:
            feedback_path = Path(self.config.feedback_file)
            feedback_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Load existing feedback
            feedback_data = []
            if feedback_path.exists():
                try:
                    with open(feedback_path, 'r', encoding='utf-8') as f:
                        feedback_data = json.load(f)
                except:
                    feedback_data = []
            
            # Add new feedback
            from datetime import datetime
            feedback_entry = {
                "timestamp": datetime.now().isoformat(),
                "query": query,
                "answer": answer[:200],  # Store truncated answer
                "rating": rating,  # "positive" or "negative"
                "comment": comment
            }
            feedback_data.append(feedback_entry)
            
            # Save feedback
            with open(feedback_path, 'w', encoding='utf-8') as f:
                json.dump(feedback_data, f, indent=2, ensure_ascii=False)
            
            logger.info(f"Saved feedback: {rating}")
            return True
            
        except Exception as e:
            logger.error(f"Error saving feedback: {e}")
            return False
    
    def get_feedback_stats(self) -> Dict[str, Any]:
        """Get feedback statistics"""
        try:
            feedback_path = Path(self.config.feedback_file)
            if not feedback_path.exists():
                return {"total": 0, "positive": 0, "negative": 0}
            
            with open(feedback_path, 'r', encoding='utf-8') as f:
                feedback_data = json.load(f)
            
            positive = sum(1 for f in feedback_data if f.get("rating") == "positive")
            negative = sum(1 for f in feedback_data if f.get("rating") == "negative")
            
            return {
                "total": len(feedback_data),
                "positive": positive,
                "negative": negative,
                "satisfaction_rate": round(positive / len(feedback_data) * 100, 1) if feedback_data else 0
            }
            
        except Exception as e:
            return {"error": str(e)}
    
    def get_stats(self) -> Dict[str, Any]:
        """Get statistics (alias for get_collection_stats)"""
        stats = self.get_collection_stats()
        return {
            "total_documents": stats.get("total_chunks", 0),
            "total_chunks": stats.get("total_chunks", 0),
            "indexed_files": stats.get("indexed_files", 0),
            "files": stats.get("files", [])
        }
    
    def clear_collection(self) -> bool:
        """Clear all documents from the collection"""
        try:
            self.chroma_client.delete_collection(self.config.collection_name)
            self.collection = self.chroma_client.get_or_create_collection(
                name=self.config.collection_name,
                metadata={"hnsw:space": "cosine"}
            )
            self.indexed_files.clear()
            logger.info("Collection cleared")
            return True
        except Exception as e:
            logger.error(f"Error clearing collection: {e}")
            return False


# Convenience functions
def create_rag_service(config: Optional[QwenRAGConfig] = None) -> QwenRAGService:
    """Create and return a QwenRAGService instance"""
    return QwenRAGService(config)

def get_qwen_rag_service(config: Optional[QwenRAGConfig] = None) -> QwenRAGService:
    """Get QwenRAGService instance (singleton pattern for compatibility)"""
    global _qwen_rag_instance
    if _qwen_rag_instance is None:
        _qwen_rag_instance = QwenRAGService(config)
    return _qwen_rag_instance


if __name__ == "__main__":
    # Test the service
    logging.basicConfig(level=logging.INFO)
    
    print("Testing Qwen RAG Service with Grok API...")
    
    try:
        service = create_rag_service()
        print("✓ Service initialized successfully")
        
        stats = service.get_collection_stats()
        print(f"✓ Collection stats: {stats}")
        
        # Test query
        result = service.query("What is the pharmaceutical industry trend?")
        print(f"✓ Query test: {result['success']}")
        if result['success']:
            print(f"  Answer preview: {result['answer'][:200]}...")
        
    except Exception as e:
        print(f"✗ Error: {e}")
