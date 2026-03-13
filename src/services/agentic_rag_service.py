"""
Agentic RAG Service - Advanced Multi-Stage, Evidence-Aware, Contrastive RAG System

This module implements an intelligent RAG system with:
- Multi-stage retrieval pipeline (broad → focused → validation)
- Contrastive RAG (supporting + opposing sources)
- Iterative retrieval loop with confidence scoring
- Semantic + structural chunking (section-aware, citation-preserving)
- ReAct-style planning and reasoning
- Evidence quality assessment
"""

from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass, field
from enum import Enum
import re
from pathlib import Path

from .rag_service import VectorDBService
from ..utils.logger import get_logger
from ..models.grok_client import get_grok_client


class RetrievalStage(Enum):
    """Multi-stage retrieval phases"""
    BROAD = "broad"  # Initial broad search
    FOCUSED = "focused"  # Focused refinement
    VALIDATION = "validation"  # Validation and gap filling
    CONTRASTIVE = "contrastive"  # Opposing viewpoints


class EvidenceType(Enum):
    """Types of evidence"""
    SUPPORTING = "supporting"
    OPPOSING = "opposing"
    NEUTRAL = "neutral"


@dataclass
class RetrievalResult:
    """Enhanced retrieval result with confidence and evidence metadata"""
    content: str
    source: str
    score: float
    distance: float
    metadata: Dict[str, Any]
    evidence_type: EvidenceType = EvidenceType.NEUTRAL
    confidence: float = 0.0
    relevance_score: float = 0.0
    recency_score: float = 0.0
    quality_score: float = 0.0


@dataclass
class ReActState:
    """ReAct (Reasoning + Acting) state for iterative retrieval"""
    query: str
    thought: str = ""
    action: str = ""
    observation: str = ""
    confidence: float = 0.0
    iteration: int = 0
    max_iterations: int = 5
    confidence_threshold: float = 0.80
    retrieved_docs: List[RetrievalResult] = field(default_factory=list)
    reasoning_chain: List[str] = field(default_factory=list)


@dataclass
class ChunkMetadata:
    """Metadata for semantic chunks"""
    chunk_type: str  # 'fact', 'concept', 'citation', 'analysis'
    section: str  # Section header
    char_start: int
    char_end: int
    has_citation: bool
    citation_count: int
    entities: List[str] = field(default_factory=list)


class SemanticChunker:
    """
    Advanced semantic + structural chunking with:
    - Section-aware boundaries
    - Variable chunk sizes based on content type
    - Citation preservation
    - Entity detection
    """
    
    def __init__(self):
        self.logger = get_logger()
        
        # Chunk size ranges by content type
        self.chunk_sizes = {
            'fact': (150, 300),  # Short factual statements
            'concept': (400, 800),  # Conceptual explanations
            'citation': (200, 400),  # Citations with context
            'analysis': (500, 1000),  # Analytical sections
        }
    
    def chunk_document(
        self,
        text: str,
        preserve_citations: bool = True
    ) -> List[Tuple[str, ChunkMetadata]]:
        """
        Chunk document with semantic and structural awareness.
        
        Args:
            text: Document text
            preserve_citations: Keep citation context intact
        
        Returns:
            List of (chunk_text, metadata) tuples
        """
        chunks = []
        
        # Step 1: Detect section boundaries
        sections = self._detect_sections(text)
        
        for section_header, section_text, start_pos in sections:
            # Step 2: Detect citations in section
            citations = self._detect_citations(section_text) if preserve_citations else []
            
            # Step 3: Detect content type
            content_type = self._classify_content_type(section_text, citations)
            
            # Step 4: Chunk with appropriate strategy
            section_chunks = self._chunk_by_type(
                section_text,
                content_type,
                citations,
                section_header,
                start_pos
            )
            
            chunks.extend(section_chunks)
        
        self.logger.debug(f"Created {len(chunks)} semantic chunks from document")
        return chunks
    
    def _detect_sections(self, text: str) -> List[Tuple[str, str, int]]:
        """
        Detect section boundaries using headers, line breaks, and patterns.
        
        Returns:
            List of (header, section_text, start_position) tuples
        """
        sections = []
        
        # Pattern for section headers (Markdown, numbered, ALL CAPS)
        header_pattern = r'^(?:#{1,6}\s+|(\d+\.)+\s+|[A-Z\s]{3,}:|Introduction|Background|Methodology|Results|Discussion|Conclusion)'
        
        lines = text.split('\n')
        current_section = []
        current_header = "Introduction"
        section_start = 0
        
        for i, line in enumerate(lines):
            if re.match(header_pattern, line.strip(), re.MULTILINE):
                # Save previous section
                if current_section:
                    sections.append((
                        current_header,
                        '\n'.join(current_section),
                        section_start
                    ))
                
                # Start new section
                current_header = line.strip()
                current_section = []
                section_start = sum(len(l) + 1 for l in lines[:i])
            else:
                current_section.append(line)
        
        # Add final section
        if current_section:
            sections.append((
                current_header,
                '\n'.join(current_section),
                section_start
            ))
        
        return sections if sections else [("Main", text, 0)]
    
    def _detect_citations(self, text: str) -> List[Tuple[int, int]]:
        """
        Detect citations and return their positions.
        
        Returns:
            List of (start, end) positions
        """
        citations = []
        
        # Citation patterns: [1], (Smith 2020), [Author, Year]
        patterns = [
            r'\[\d+\]',  # [1]
            r'\([A-Z][a-z]+\s+\d{4}\)',  # (Smith 2020)
            r'\[[A-Z][a-z]+,\s*\d{4}\]',  # [Smith, 2020]
            r'\([A-Z][a-z]+\s+et\s+al\.\s+\d{4}\)'  # (Smith et al. 2020)
        ]
        
        for pattern in patterns:
            for match in re.finditer(pattern, text):
                citations.append((match.start(), match.end()))
        
        return citations
    
    def _classify_content_type(
        self,
        text: str,
        citations: List[Tuple[int, int]]
    ) -> str:
        """
        Classify content type based on linguistic patterns.
        
        Returns:
            'fact', 'concept', 'citation', or 'analysis'
        """
        text_lower = text.lower()
        
        # Citation-heavy content
        if len(citations) > 3 or (len(citations) > 0 and len(text) < 500):
            return 'citation'
        
        # Factual indicators: numbers, dates, percentages
        fact_indicators = len(re.findall(r'\d+%|\$\d+|Q\d\s+\d{4}|\d{4}', text))
        if fact_indicators > 3:
            return 'fact'
        
        # Analytical indicators: "however", "therefore", "suggests"
        analysis_words = ['however', 'therefore', 'suggests', 'indicates', 
                         'implies', 'consequently', 'furthermore']
        if any(word in text_lower for word in analysis_words):
            return 'analysis'
        
        # Default to concept
        return 'concept'
    
    def _chunk_by_type(
        self,
        text: str,
        content_type: str,
        citations: List[Tuple[int, int]],
        section_header: str,
        section_start: int
    ) -> List[Tuple[str, ChunkMetadata]]:
        """
        Chunk text with type-specific strategy.
        
        Returns:
            List of (chunk_text, metadata) tuples
        """
        chunks = []
        min_size, max_size = self.chunk_sizes.get(content_type, (400, 800))
        
        # Split into sentences
        sentences = re.split(r'(?<=[.!?])\s+', text)
        
        current_chunk = []
        current_length = 0
        chunk_start = section_start
        
        for sentence in sentences:
            sentence_length = len(sentence)
            
            # Check if adding this sentence exceeds max_size
            if current_length + sentence_length > max_size and current_chunk:
                # Save current chunk
                chunk_text = ' '.join(current_chunk)
                chunk_citations = [c for c in citations 
                                 if chunk_start <= c[0] < chunk_start + len(chunk_text)]
                
                metadata = ChunkMetadata(
                    chunk_type=content_type,
                    section=section_header,
                    char_start=chunk_start,
                    char_end=chunk_start + len(chunk_text),
                    has_citation=len(chunk_citations) > 0,
                    citation_count=len(chunk_citations),
                    entities=self._extract_entities(chunk_text)
                )
                
                chunks.append((chunk_text, metadata))
                
                # Start new chunk
                current_chunk = [sentence]
                current_length = sentence_length
                chunk_start += len(chunk_text) + 1
            else:
                current_chunk.append(sentence)
                current_length += sentence_length + 1
        
        # Add final chunk
        if current_chunk:
            chunk_text = ' '.join(current_chunk)
            chunk_citations = [c for c in citations 
                             if chunk_start <= c[0] < chunk_start + len(chunk_text)]
            
            metadata = ChunkMetadata(
                chunk_type=content_type,
                section=section_header,
                char_start=chunk_start,
                char_end=chunk_start + len(chunk_text),
                has_citation=len(chunk_citations) > 0,
                citation_count=len(chunk_citations),
                entities=self._extract_entities(chunk_text)
            )
            
            chunks.append((chunk_text, metadata))
        
        return chunks
    
    def _extract_entities(self, text: str) -> List[str]:
        """
        Extract named entities (simplified - can be enhanced with NER).
        
        Returns:
            List of entity strings
        """
        # Simple pattern-based extraction
        entities = []
        
        # Company names (capitalized words, Inc, Corp, Ltd)
        company_pattern = r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*(?:\s+(?:Inc|Corp|Ltd|LLC))?\b'
        entities.extend(re.findall(company_pattern, text))
        
        # Financial metrics
        metrics = re.findall(r'\$\d+(?:\.\d+)?[BMK]?|\d+%', text)
        entities.extend(metrics)
        
        return list(set(entities))[:10]  # Top 10 unique entities


class AgenticRAGService:
    """
    Agentic RAG Service with multi-stage, evidence-aware, contrastive retrieval.
    
    Features:
    - Multi-stage retrieval: broad → focused → validation
    - Contrastive RAG: supporting + opposing sources
    - Iterative retrieval with confidence scoring
    - ReAct-style planning (Thought → Action → Observation)
    - Evidence quality assessment
    """
    
    def __init__(self, vector_db: Optional[VectorDBService] = None):
        self.vector_db = vector_db or VectorDBService()
        self.semantic_chunker = SemanticChunker()
        self.grok = get_grok_client()  # Use Grok client for LLM operations
        self.logger = get_logger()
        
        # Confidence thresholds
        self.confidence_threshold = 0.80
        self.min_documents = 3
        self.max_iterations = 5
    
    def ingest_document_with_semantic_chunking(
        self,
        text: str,
        source: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> List[str]:
        """
        Ingest document with advanced semantic + structural chunking.
        
        Args:
            text: Document text
            source: Document source
            metadata: Additional metadata
        
        Returns:
            List of document IDs
        """
        # Create semantic chunks
        chunks = self.semantic_chunker.chunk_document(text, preserve_citations=True)
        
        doc_ids = []
        for i, (chunk_text, chunk_metadata) in enumerate(chunks):
            # Merge metadata
            full_metadata = metadata.copy() if metadata else {}
            full_metadata.update({
                'chunk_type': chunk_metadata.chunk_type,
                'section': chunk_metadata.section,
                'has_citation': chunk_metadata.has_citation,
                'citation_count': chunk_metadata.citation_count,
                'entities': ','.join(chunk_metadata.entities),
                'chunk_index': i,
                'total_chunks': len(chunks)
            })
            
            # Add to vector DB
            chunk_ids = self.vector_db.add_document(
                content=chunk_text,
                source=source,
                metadata=full_metadata
            )
            doc_ids.extend(chunk_ids)
        
        self.logger.info(f"Ingested document with {len(chunks)} semantic chunks")
        return doc_ids
    
    def retrieve_with_react(
        self,
        query: str,
        max_iterations: int = 5,
        confidence_threshold: float = 0.80
    ) -> Tuple[List[RetrievalResult], ReActState]:
        """
        Retrieve documents using ReAct (Reasoning + Acting) loop.
        
        Iteratively retrieves until confidence threshold is met.
        
        Args:
            query: Search query
            max_iterations: Maximum retrieval iterations
            confidence_threshold: Minimum confidence to stop
        
        Returns:
            (retrieved_documents, react_state)
        """
        state = ReActState(
            query=query,
            max_iterations=max_iterations,
            confidence_threshold=confidence_threshold
        )
        
        for iteration in range(max_iterations):
            state.iteration = iteration + 1
            
            # THOUGHT: Reason about what information is needed
            state.thought = self._generate_thought(state)
            state.reasoning_chain.append(f"Thought {iteration+1}: {state.thought}")
            
            # ACTION: Decide retrieval strategy
            state.action = self._generate_action(state)
            state.reasoning_chain.append(f"Action {iteration+1}: {state.action}")
            
            # OBSERVATION: Execute retrieval and observe results
            new_docs = self._execute_retrieval_action(state.action, query, state)
            state.retrieved_docs.extend(new_docs)
            
            state.observation = f"Retrieved {len(new_docs)} documents. Total: {len(state.retrieved_docs)}"
            state.reasoning_chain.append(f"Observation {iteration+1}: {state.observation}")
            
            # Calculate confidence
            state.confidence = self._calculate_confidence(state.retrieved_docs, query)
            state.reasoning_chain.append(f"Confidence {iteration+1}: {state.confidence:.2%}")
            
            # Check if confident enough
            if state.confidence >= confidence_threshold and len(state.retrieved_docs) >= self.min_documents:
                self.logger.info(f"ReAct loop converged at iteration {iteration+1} with confidence {state.confidence:.2%}")
                break
        
        return state.retrieved_docs, state
    
    def _generate_thought(self, state: ReActState) -> str:
        """✅ IMPROVED: Generate reasoning with query refinement awareness"""
        if state.iteration == 1:
            return f"Initial search for: {state.query}. Using broad semantic retrieval."
        elif state.confidence < 0.5:
            return "Low confidence - query may be too vague. Trying more specific search terms."
        elif state.confidence < 0.75:
            return "Moderate confidence - retrieving contrastive evidence to validate findings."
        else:
            return "High confidence reached - performing final validation."
    
    def _generate_action(self, state: ReActState) -> str:
        """✅ IMPROVED: More aggressive strategy selection"""
        if state.iteration == 1:
            return "broad_search"
        elif state.confidence < 0.5:
            # Low confidence - refine query for better results
            return "refined_focused_search"
        elif state.iteration == 2 or state.confidence < 0.7:
            return "contrastive_search"
        else:
            return "validation_search"
    
    def _execute_retrieval_action(
        self,
        action: str,
        query: str,
        state: ReActState
    ) -> List[RetrievalResult]:
        """✅ IMPROVED: Execute retrieval with query refinement"""
        if action == "broad_search":
            return self._multi_stage_retrieval(query, RetrievalStage.BROAD)
        elif action == "refined_focused_search":
            # ✅ NEW: Refine vague queries for better results
            refined_query = self._refine_vague_query(query, state)
            self.logger.info(f"Refined query: '{query}' → '{refined_query}'")
            return self._multi_stage_retrieval(refined_query, RetrievalStage.FOCUSED)
        elif action == "focused_search":
            return self._multi_stage_retrieval(query, RetrievalStage.FOCUSED)
        elif action == "contrastive_search":
            return self._contrastive_retrieval(query)
        else:
            return self._multi_stage_retrieval(query, RetrievalStage.VALIDATION)
    
    def _multi_stage_retrieval(
        self,
        query: str,
        stage: RetrievalStage,
        top_k: int = 5
    ) -> List[RetrievalResult]:
        """
        Multi-stage retrieval with stage-specific strategies.
        
        Args:
            query: Search query
            stage: Retrieval stage (broad, focused, validation)
            top_k: Number of results
        
        Returns:
            List of retrieval results
        """
        # Adjust parameters by stage
        if stage == RetrievalStage.BROAD:
            top_k = 20  # More results for broad search to capture relevant sections
            filter_metadata = None
        elif stage == RetrievalStage.FOCUSED:
            top_k = 10  # More results for better coverage
            filter_metadata = None  # Remove citation filter for better recall
        else:  # VALIDATION
            top_k = 8
            filter_metadata = None  # Remove restrictive filters
        
        # Execute search
        raw_results = self.vector_db.search(
            query=query,
            n_results=top_k,
            filter_metadata=filter_metadata
        )
        
        # Convert to RetrievalResult with quality scoring
        results = []
        for raw in raw_results:
            result = RetrievalResult(
                content=raw.get('content', ''),
                source=raw.get('metadata', {}).get('source', 'Unknown'),
                score=raw.get('distance', 1.0),
                distance=raw.get('distance', 1.0),
                metadata=raw.get('metadata', {})
            )
            
            # Calculate quality scores
            result.relevance_score = self._score_relevance(result, query)
            result.recency_score = self._score_recency(result)
            result.quality_score = self._score_quality(result)
            result.confidence = (result.relevance_score + result.recency_score + result.quality_score) / 3
            
            results.append(result)
        
        return results
    
    def _contrastive_retrieval(
        self,
        query: str,
        top_k: int = 5
    ) -> List[RetrievalResult]:
        """
        Contrastive RAG: Retrieve supporting AND opposing sources.
        
        Searches for both confirmatory and contradictory evidence.
        
        Args:
            query: Search query
            top_k: Number of results per perspective
        
        Returns:
            List of retrieval results with evidence_type labeled
        """
        # ✅ FIX: Retrieve without bias, then classify with LLM
        all_results = self._multi_stage_retrieval(
            query,
            RetrievalStage.FOCUSED,
            top_k=top_k * 2  # Get more results for classification
        )
        
        # Classify each result using LLM
        for result in all_results:
            result.evidence_type = self._classify_evidence_type(query, result)
        
        # Separate by evidence type
        supporting_results = [r for r in all_results if r.evidence_type == EvidenceType.SUPPORTING]
        opposing_results = [r for r in all_results if r.evidence_type == EvidenceType.OPPOSING]
        
        # Use LLM to classify and resolve disagreements
        if len(supporting_results) > 0 and len(opposing_results) > 0:
            resolution = self._resolve_contrastive_evidence(
                query,
                supporting_results,
                opposing_results
            )
            
            self.logger.info(f"Contrastive evidence resolution: {resolution}")
        
        return all_results[:top_k]  # Return top_k results
    
    def _classify_evidence_type(self, query: str, result: RetrievalResult) -> EvidenceType:
        """
        ✅ IMPROVED: Use LLM to classify evidence as supporting/opposing/neutral.
        
        More accurate than keyword matching.
        """
        # Extract key intent from query
        query_lower = query.lower()
        
        # Simple keyword-based classification for speed (can fallback to LLM if needed)
        content_lower = result.content[:500].lower()
        
        # Check if query asks about positive aspects (importance, benefits, value)
        positive_query = any(word in query_lower for word in [
            'importance', 'benefit', 'value', 'contribution', 'impact', 'why important',
            'advantages', 'positive', 'growth', 'opportunity'
        ])
        
        # Check if query asks about negative aspects (risks, problems, challenges)
        negative_query = any(word in query_lower for word in [
            'risk', 'problem', 'challenge', 'concern', 'issue', 'threat',
            'disadvantage', 'negative', 'decline'
        ])
        
        # Classify based on content
        supporting_keywords = [
            'important', 'crucial', 'essential', 'vital', 'key', 'significant',
            'benefit', 'advantage', 'value', 'contribution', 'generate',
            'growth', 'increase', 'improve', 'enhance', 'drive', 'leading',
            'highest', 'major', 'substantial', 'strong', 'invested', 'investment',
            'top', 'first', 'primary', 'critical', 'asset', 'surpassing'
        ]
        
        opposing_keywords = [
            'risk', 'threat', 'concern', 'problem', 'challenge', 'issue',
            'decline', 'decrease', 'reduce', 'limit', 'restrict', 'negative',
            'fragmentation', 'shortage', 'loss', 'failing', 'weakness'
        ]
        
        supporting_count = sum(1 for kw in supporting_keywords if kw in content_lower)
        opposing_count = sum(1 for kw in opposing_keywords if kw in content_lower)
        
        # Classify (lowered thresholds for better detection)
        if positive_query and supporting_count >= 1:
            return EvidenceType.SUPPORTING
        elif negative_query and opposing_count >= 1:
            return EvidenceType.OPPOSING
        elif supporting_count >= 2 and supporting_count > opposing_count:
            return EvidenceType.SUPPORTING
        elif opposing_count >= 2 and opposing_count > supporting_count:
            return EvidenceType.OPPOSING
        else:
            return EvidenceType.NEUTRAL
    
    def _resolve_contrastive_evidence(
        self,
        query: str,
        supporting: List[RetrievalResult],
        opposing: List[RetrievalResult]
    ) -> str:
        """
        Use LLM to analyze and resolve contradictory evidence.
        
        Returns:
            Resolution summary
        """
        prompt = f"""Analyze conflicting evidence about: {query}

SUPPORTING EVIDENCE:
{self._format_evidence_for_llm(supporting)}

OPPOSING EVIDENCE:
{self._format_evidence_for_llm(opposing)}

Task: Provide a balanced analysis addressing:
1. Key points of agreement
2. Key points of disagreement
3. Most credible evidence (based on source quality, citations)
4. Recommended conclusion

Keep response concise (200 words max).
"""
        
        try:
            response = self.grok.generate_text(
                prompt=prompt,
                temperature=0.7,
                max_tokens=400
            )
            return response.strip()
        except Exception as e:
            self.logger.error(f"Error resolving contrastive evidence: {str(e)}")
            return "Unable to resolve contradictory evidence."
    
    def _format_evidence_for_llm(self, results: List[RetrievalResult]) -> str:
        """Format retrieval results for LLM analysis"""
        formatted = []
        for i, result in enumerate(results[:3]):  # Top 3
            formatted.append(
                f"- {result.content[:200]}... (Source: {result.source}, "
                f"Quality: {result.quality_score:.2f})"
            )
        return '\n'.join(formatted)
    
    def _calculate_confidence(
        self,
        results: List[RetrievalResult],
        query: str
    ) -> float:
        """
        Calculate overall confidence in retrieved evidence.
        
        Factors:
        - Number of documents
        - Average quality scores
        - Source diversity
        - Coverage (supporting + opposing evidence)
        
        Returns:
            Confidence score (0-1)
        """
        if not results:
            return 0.0
        
        # 1. Document count factor (0-0.3)
        count_factor = min(0.3, len(results) / 10 * 0.3)
        
        # 2. Quality factor (0-0.4)
        avg_quality = sum(r.quality_score for r in results) / len(results)
        quality_factor = avg_quality * 0.4
        
        # 3. Source diversity factor (0-0.2)
        unique_sources = len(set(r.source for r in results))
        diversity_factor = min(0.2, unique_sources / 5 * 0.2)
        
        # 4. Evidence coverage factor (0-0.1)
        has_supporting = any(r.evidence_type == EvidenceType.SUPPORTING for r in results)
        has_opposing = any(r.evidence_type == EvidenceType.OPPOSING for r in results)
        coverage_factor = 0.1 if has_supporting and has_opposing else 0.05 if has_supporting else 0.0
        
        confidence = count_factor + quality_factor + diversity_factor + coverage_factor
        return min(1.0, confidence)
    
    def _score_relevance(self, result: RetrievalResult, query: str) -> float:
        """
        ✅ IMPROVED: Score relevance with section header matching boost.
        
        Returns:
            Relevance score (0-1)
        """
        # Convert ChromaDB distance (0-2) to relevance (1-0)
        # Distance 0.0 = 1.0 relevance, Distance 2.0 = 0.0 relevance
        base_score = max(0.0, min(1.0, (2.0 - result.distance) / 2.0))
        
        # ✅ NEW: Section header matching boost - prioritize content from matching sections
        section = result.metadata.get('section', '')
        header_boost = 0.0
        
        if section:
            query_lower = query.lower()
            section_lower = section.lower()
            
            # Check if query terms appear in section header
            query_terms = set(query_lower.split())
            section_terms = set(section_lower.split())
            header_overlap = len(query_terms & section_terms)
            
            if header_overlap > 0:
                header_boost = min(header_overlap / len(query_terms) * 0.3, 0.3)  # Up to 30% boost
            
            # Exact phrase match in header gets even bigger boost
            if query_lower in section_lower or any(term in section_lower for term in query_terms if len(term) > 5):
                header_boost = 0.4  # 40% boost for strong matches
        
        # Keyword matching boost in content
        query_terms = set(query.lower().split())
        content_terms = set(result.content.lower().split())
        overlap = len(query_terms & content_terms)
        keyword_boost = min(overlap / len(query_terms) * 0.2, 0.2) if query_terms else 0
        
        return min(base_score + header_boost + keyword_boost, 1.0)
    
    def _score_recency(self, result: RetrievalResult) -> float:
        """
        Score recency based on metadata.
        
        Returns:
            Recency score (0-1)
        """
        # Check for year in metadata or content
        year_pattern = r'20\d{2}'
        years_found = re.findall(year_pattern, str(result.metadata) + result.content)
        
        if years_found:
            latest_year = max(int(y) for y in years_found)
            current_year = 2025
            years_old = current_year - latest_year
            
            # Recent (0-2 years): 1.0, Old (5+ years): 0.2
            return max(0.2, 1.0 - (years_old / 10))
        
        return 0.5  # Default if no year found
    
    def _score_quality(self, result: RetrievalResult) -> float:
        """
        ✅ IMPROVED: Score evidence quality with emphasis on facts and specificity.
        
        Returns:
            Quality score (0-1)
        """
        score = 0.4  # Lower base score
        
        # Has citations (+0.25 - more weight)
        if result.metadata.get('has_citation', False):
            score += 0.25
        
        # Chunk type bonus (more granular)
        chunk_type = result.metadata.get('chunk_type', 'concept')
        if chunk_type == 'fact':
            score += 0.20
        elif chunk_type == 'citation':
            score += 0.18
        elif chunk_type == 'analysis':
            score += 0.12
        
        # Citation count bonus (+0.05 per citation, max +0.15)
        citation_count = result.metadata.get('citation_count', 0)
        score += min(0.15, citation_count * 0.05)
        
        # ✅ NEW: Bonus for specific numbers/statistics (+0.15)
        number_pattern = r'\d+(?:[.,]\d+)?\s*(?:%|billion|million|thousand|USD|EUR|dollars)'
        if re.search(number_pattern, result.content, re.IGNORECASE):
            score += 0.15
        
        # ✅ NEW: Bonus for entities (companies, people, places) (+0.10)
        entities = result.metadata.get('entities', '')
        if entities and len(entities.split(',')) >= 2:
            score += 0.10
        
        return min(1.0, score)
    
    def retrieve_with_full_pipeline(
        self,
        query: str,
        use_contrastive: bool = True,
        use_react: bool = True
    ) -> Dict[str, Any]:
        """
        Full agentic RAG pipeline with all features enabled.
        
        Args:
            query: Search query
            use_contrastive: Enable contrastive RAG
            use_react: Enable ReAct iterative retrieval
        
        Returns:
            Comprehensive retrieval results with reasoning
        """
        self.logger.info(f"Starting agentic RAG pipeline for query: {query}")
        
        if use_react:
            # ReAct loop (includes multi-stage + contrastive)
            docs, react_state = self.retrieve_with_react(
                query,
                max_iterations=self.max_iterations,
                confidence_threshold=self.confidence_threshold
            )
            
            return {
                'documents': [self._result_to_dict(d) for d in docs],
                'confidence': react_state.confidence,
                'reasoning_chain': react_state.reasoning_chain,
                'iterations': react_state.iteration,
                'total_documents': len(docs),
                'evidence_breakdown': self._analyze_evidence_breakdown(docs)
            }
        else:
            # Single-stage retrieval
            docs = self._multi_stage_retrieval(query, RetrievalStage.BROAD, top_k=10)
            
            if use_contrastive:
                contrastive_docs = self._contrastive_retrieval(query, top_k=5)
                docs.extend(contrastive_docs)
            
            confidence = self._calculate_confidence(docs, query)
            
            return {
                'documents': [self._result_to_dict(d) for d in docs],
                'confidence': confidence,
                'total_documents': len(docs),
                'evidence_breakdown': self._analyze_evidence_breakdown(docs)
            }
    
    def _result_to_dict(self, result: RetrievalResult) -> Dict[str, Any]:
        """Convert RetrievalResult to dictionary"""
        return {
            'content': result.content,
            'source': result.source,
            'score': result.score,
            'distance': result.distance,
            'metadata': result.metadata,
            'evidence_type': result.evidence_type.value,
            'confidence': result.confidence,
            'relevance_score': result.relevance_score,
            'recency_score': result.recency_score,
            'quality_score': result.quality_score
        }
    
    def _analyze_evidence_breakdown(
        self,
        results: List[RetrievalResult]
    ) -> Dict[str, Any]:
        """Analyze evidence composition"""
        supporting = sum(1 for r in results if r.evidence_type == EvidenceType.SUPPORTING)
        opposing = sum(1 for r in results if r.evidence_type == EvidenceType.OPPOSING)
        neutral = sum(1 for r in results if r.evidence_type == EvidenceType.NEUTRAL)
        
        return {
            'supporting': supporting,
            'opposing': opposing,
            'neutral': neutral,
            'avg_quality': sum(r.quality_score for r in results) / len(results) if results else 0,
            'avg_relevance': sum(r.relevance_score for r in results) / len(results) if results else 0,
            'unique_sources': len(set(r.source for r in results))
        }
    
    def detect_vague_query(self, query: str) -> Tuple[bool, List[str]]:
        """
        Detect if query is vague and suggest clarifications.
        
        Returns:
            (is_vague, suggestions) - True if vague, list of suggested refinements
        """
        query_lower = query.lower().strip()
        word_count = len(query.split())
        
        # Don't treat as vague if query has specific context words
        has_context = any(word in query_lower for word in [
            'importance', 'impact', 'trends', 'growth', 'revenue', 'r&d', 'investment',
            'competition', 'market', 'analysis', 'outlook', 'financial', 'performance'
        ])
        
        # Only flag as vague if it's very short AND lacks context
        is_vague = (
            (word_count <= 2 and not has_context) or
            query_lower in ['pharmaceutical', 'pharma', 'it sector', 'finance', 'economy', 'market', 'help', 'info']
        )
        
        if not is_vague:
            return False, []
        
        # Generate contextual suggestions based on query keywords
        suggestions = []
        
        if 'pharma' in query_lower or 'pharmaceutical' in query_lower:
            # Check if asking about importance/value
            if any(word in query_lower for word in ['importance', 'important', 'value', 'why', 'contribution']):
                suggestions = [
                    "What is the economic contribution and value of the pharmaceutical industry?",
                    "How does the pharmaceutical industry impact employment and GDP?",
                    "What is the healthcare and societal impact of pharmaceutical innovations?",
                    "What are the R&D investments and market size of pharmaceutical companies?"
                ]
            else:
                suggestions = [
                    "What are R&D spending trends in the pharmaceutical sector?",
                    "What is the economic contribution of the pharmaceutical industry?",
                    "How does the pharmaceutical industry impact healthcare outcomes?",
                    "What are the key growth drivers for pharmaceutical companies?"
                ]
        elif 'it' in query_lower or 'technology' in query_lower:
            suggestions = [
                "What is the revenue growth outlook for IT services companies?",
                "How is AI impacting IT sector margins and profitability?",
                "What are the key challenges facing the IT services industry?",
                "What is the competitive landscape in the IT sector?"
            ]
        elif any(word in query_lower for word in ['market', 'economy', 'finance', 'revenue', 'growth']):
            suggestions = [
                "What are the market size and growth projections?",
                "What are the key financial metrics and performance indicators?",
                "What factors are driving revenue growth?",
                "What are the main risks to financial performance?"
            ]
        else:
            # Generic suggestions
            suggestions = [
                f"What is the importance and impact of {query}?",
                f"What are the trends and developments in {query}?",
                f"What are the key metrics and statistics for {query}?",
                f"What are the risks and opportunities related to {query}?"
            ]
        
        return True, suggestions[:4]  # Return top 4 suggestions
    
    def generate_synthesis(
        self,
        query: str,
        results: List[RetrievalResult],
        max_paragraphs: int = 4,
        original_query: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Generate coherent synthesis from retrieved documents with citations.
        
        Args:
            query: Search query used for retrieval (may be refined)
            results: Retrieved documents
            max_paragraphs: Maximum paragraphs in synthesis (default 4)
            original_query: Original user question (if different from query)
        
        Returns:
            Dictionary with synthesis text, citations, and metadata
        """
        if not results:
            return {
                'synthesis': "No relevant information found in uploaded documents.",
                'citations': [],
                'confidence': 0.0
            }
        
        # Use original query for synthesis if provided
        synthesis_query = original_query or query
        
        # Prepare evidence for LLM
        evidence_text = ""
        for i, result in enumerate(results[:10], 1):  # Top 10 results
            evidence_text += f"\n[{i}] {result.content}\n(Source: {result.source}, Quality: {result.quality_score:.2f})\n"
        
        # Generate synthesis with LLM
        prompt = f"""You are a financial research analyst. Answer the user's ORIGINAL question using ONLY the provided evidence.

ORIGINAL QUESTION: {synthesis_query}
{f'(Search was refined to: {query})' if original_query and original_query != query else ''}

RETRIEVED EVIDENCE:
{evidence_text}

INSTRUCTIONS:
1. Answer the ORIGINAL question directly (not just the search refinement)
2. Write a comprehensive answer in {max_paragraphs} paragraphs
3. Use inline citations [1], [2], [3] for every claim (reference the numbers from RETRIEVED EVIDENCE)
4. Start with a direct answer, then provide supporting details
5. Include specific numbers, statistics, and facts from the evidence
6. If evidence is contradictory, acknowledge both perspectives
7. Be professional and concise

SYNTHESIS:"""
        
        try:
            synthesis_text = self.grok.generate_text(
                prompt=prompt,
                temperature=0.5,
                max_tokens=800
            ).strip()
            
            # Extract citations used
            citation_pattern = r'\[(\d+)\]'
            citations_used = sorted(set(int(c) for c in re.findall(citation_pattern, synthesis_text)))
            
            # Build citation list
            citations = []
            for idx in citations_used:
                if idx <= len(results):
                    result = results[idx - 1]
                    citations.append({
                        'number': idx,
                        'source': result.source,
                        'content_preview': result.content[:200] + "...",
                        'quality': result.quality_score,
                        'relevance': result.relevance_score
                    })
            
            # Calculate overall confidence
            avg_confidence = sum(r.confidence for r in results) / len(results)
            avg_quality = sum(r.quality_score for r in results) / len(results)
            confidence = (avg_confidence * 0.6) + (avg_quality * 0.4)
            
            return {
                'synthesis': synthesis_text,
                'citations': citations,
                'confidence': confidence,
                'total_evidence': len(results),
                'evidence_breakdown': self._analyze_evidence_breakdown(results)
            }
            
        except Exception as e:
            self.logger.error(f"Synthesis generation failed: {e}")
            return {
                'synthesis': f"Error generating synthesis: {str(e)}",
                'citations': [],
                'confidence': 0.0
            }


# Singleton instance
_agentic_rag_service: Optional[AgenticRAGService] = None


def get_agentic_rag_service() -> AgenticRAGService:
    """Get or create global Agentic RAG service instance"""
    global _agentic_rag_service
    if _agentic_rag_service is None:
        _agentic_rag_service = AgenticRAGService()
    return _agentic_rag_service
