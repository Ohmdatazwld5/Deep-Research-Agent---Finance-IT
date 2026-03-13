"""
GraphRAG Service - Knowledge Graph Enhanced RAG for Financial Research

Implements GraphRAG (Graph-based Retrieval-Augmented Generation) with:
- Entity extraction (companies, metrics, events)
- Relationship extraction (partnerships, acquisitions, comparisons)
- Knowledge graph storage using NetworkX
- Graph-based retrieval for complex queries
- Community detection for global summarization queries

Reference: Microsoft GraphRAG paper (2024)
"""

from typing import List, Dict, Any, Optional, Tuple, Set
from dataclasses import dataclass, field
from enum import Enum
import re
import json
import hashlib
from collections import defaultdict
from pathlib import Path

import networkx as nx

from ..utils.logger import get_logger
from ..models.grok_client import get_grok_client


class EntityType(Enum):
    """Types of entities in financial domain"""
    COMPANY = "company"
    PERSON = "person"
    METRIC = "metric"
    EVENT = "event"
    SECTOR = "sector"
    PRODUCT = "product"
    LOCATION = "location"
    DATE = "date"
    MONEY = "money"


class RelationType(Enum):
    """Types of relationships between entities"""
    COMPETES_WITH = "competes_with"
    PARTNERS_WITH = "partners_with"
    ACQUIRED = "acquired"
    INVESTED_IN = "invested_in"
    EMPLOYS = "employs"
    LOCATED_IN = "located_in"
    REPORTED = "reported"
    INCREASED = "increased"
    DECREASED = "decreased"
    LEADS = "leads"
    SUBSIDIARY_OF = "subsidiary_of"
    SUPPLIES_TO = "supplies_to"


@dataclass
class Entity:
    """Represents an entity in the knowledge graph"""
    id: str
    name: str
    entity_type: EntityType
    attributes: Dict[str, Any] = field(default_factory=dict)
    source_chunks: List[str] = field(default_factory=list)
    mention_count: int = 1
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "name": self.name,
            "type": self.entity_type.value,
            "attributes": self.attributes,
            "mention_count": self.mention_count
        }


@dataclass
class Relationship:
    """Represents a relationship between entities"""
    source_id: str
    target_id: str
    relation_type: RelationType
    weight: float = 1.0
    attributes: Dict[str, Any] = field(default_factory=dict)
    source_chunk: str = ""
    evidence: str = ""
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "source": self.source_id,
            "target": self.target_id,
            "type": self.relation_type.value,
            "weight": self.weight,
            "evidence": self.evidence[:200]
        }


@dataclass
class GraphRAGResult:
    """Result from GraphRAG retrieval"""
    entities: List[Entity]
    relationships: List[Relationship]
    subgraph: nx.Graph
    context_chunks: List[str]
    community_summaries: List[str]
    confidence: float


class EntityExtractor:
    """
    Extracts entities from financial documents.
    Uses pattern matching + LLM for comprehensive extraction.
    """
    
    def __init__(self):
        self.logger = get_logger()
        self.grok = get_grok_client()
        
        # Financial entity patterns
        self.patterns = {
            EntityType.COMPANY: [
                r'\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\s+(?:Inc|Corp|Ltd|LLC|Limited|Corporation|Company)\b',
                r'\b(TCS|Infosys|Wipro|HCL|Tech Mahindra|Cognizant|Accenture|IBM|Microsoft|Google|Apple)\b',
                r'\b(Pfizer|Novartis|Roche|Merck|J&J|Johnson & Johnson|AstraZeneca|GSK|Moderna|Eli Lilly)\b',
            ],
            EntityType.METRIC: [
                r'\b(revenue|profit|margin|EBITDA|EPS|P/E|ROE|ROI|growth|market cap)\b',
                r'\b(operating income|net income|gross margin|operating margin|free cash flow)\b',
            ],
            EntityType.MONEY: [
                r'\$\s*\d+(?:\.\d+)?\s*(?:billion|million|B|M|bn|mn|trillion|T)\b',
                r'(?:USD|INR|EUR)\s*\d+(?:\.\d+)?\s*(?:billion|million|B|M|bn|mn)?\b',
                r'\d+(?:\.\d+)?%\s*(?:growth|increase|decrease|margin|return)\b',
            ],
            EntityType.DATE: [
                r'\b(?:Q[1-4]\s+)?(?:FY\s*)?\d{4}\b',
                r'\b(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{4}\b',
            ],
            EntityType.SECTOR: [
                r'\b(IT services|technology|pharmaceutical|healthcare|fintech|banking|insurance|automotive)\b',
            ],
        }
    
    def extract_entities(self, text: str, use_llm: bool = True) -> List[Entity]:
        """
        Extract entities from text using patterns and optionally LLM.
        
        Args:
            text: Document text
            use_llm: Whether to use LLM for enhanced extraction
        
        Returns:
            List of extracted entities
        """
        entities = []
        seen_names = set()
        
        # Pattern-based extraction
        for entity_type, patterns in self.patterns.items():
            for pattern in patterns:
                matches = re.findall(pattern, text, re.IGNORECASE)
                for match in matches:
                    name = match.strip() if isinstance(match, str) else match[0].strip()
                    if name and name.lower() not in seen_names and len(name) > 2:
                        seen_names.add(name.lower())
                        entity_id = self._generate_id(name, entity_type)
                        entities.append(Entity(
                            id=entity_id,
                            name=name,
                            entity_type=entity_type,
                            source_chunks=[text[:500]]
                        ))
        
        # LLM-based extraction for complex entities
        if use_llm and len(text) > 100:
            llm_entities = self._extract_with_llm(text)
            for e in llm_entities:
                if e.name.lower() not in seen_names:
                    seen_names.add(e.name.lower())
                    entities.append(e)
        
        self.logger.debug(f"Extracted {len(entities)} entities from text")
        return entities
    
    def _extract_with_llm(self, text: str) -> List[Entity]:
        """Use LLM for advanced entity extraction"""
        prompt = f"""Extract financial entities from this text. Return JSON array.

Text: {text[:2000]}

Extract:
- Companies (name, ticker if mentioned)
- People (executives, analysts)
- Financial metrics (revenue, profit, etc with values)
- Events (acquisitions, launches, earnings)

Return format:
[{{"name": "...", "type": "company|person|metric|event", "value": "optional"}}]

Return ONLY valid JSON array, no other text."""
        
        try:
            response = self.grok.generate(prompt, max_tokens=1000)
            # Parse JSON from response
            json_match = re.search(r'\[.*\]', response, re.DOTALL)
            if json_match:
                data = json.loads(json_match.group())
                entities = []
                for item in data:
                    entity_type = self._map_type(item.get("type", "company"))
                    entities.append(Entity(
                        id=self._generate_id(item["name"], entity_type),
                        name=item["name"],
                        entity_type=entity_type,
                        attributes={"value": item.get("value")} if item.get("value") else {}
                    ))
                return entities
        except Exception as e:
            self.logger.debug(f"LLM entity extraction failed: {e}")
        
        return []
    
    def _generate_id(self, name: str, entity_type: EntityType) -> str:
        """Generate unique entity ID"""
        return hashlib.md5(f"{name.lower()}_{entity_type.value}".encode()).hexdigest()[:12]
    
    def _map_type(self, type_str: str) -> EntityType:
        """Map string to EntityType"""
        mapping = {
            "company": EntityType.COMPANY,
            "person": EntityType.PERSON,
            "metric": EntityType.METRIC,
            "event": EntityType.EVENT,
            "sector": EntityType.SECTOR,
            "product": EntityType.PRODUCT,
            "location": EntityType.LOCATION,
            "date": EntityType.DATE,
            "money": EntityType.MONEY,
        }
        return mapping.get(type_str.lower(), EntityType.COMPANY)


class RelationshipExtractor:
    """
    Extracts relationships between entities using patterns and LLM.
    """
    
    def __init__(self):
        self.logger = get_logger()
        self.grok = get_grok_client()
        
        # Relationship patterns
        self.patterns = {
            RelationType.ACQUIRED: [
                r'(\w+)\s+(?:acquired|bought|purchased)\s+(\w+)',
                r'(\w+)\s+acquisition\s+(?:of|by)\s+(\w+)',
            ],
            RelationType.PARTNERS_WITH: [
                r'(\w+)\s+(?:partnered|partnership)\s+(?:with)?\s*(\w+)',
                r'(\w+)\s+and\s+(\w+)\s+(?:announced|signed)\s+(?:a\s+)?partnership',
            ],
            RelationType.COMPETES_WITH: [
                r'(\w+)\s+(?:competes|competing|competition)\s+(?:with|against)\s+(\w+)',
                r'(\w+)\s+(?:vs|versus)\s+(\w+)',
            ],
            RelationType.REPORTED: [
                r'(\w+)\s+reported\s+(\w+(?:\s+\w+)?)\s+(?:of|at)',
            ],
            RelationType.INVESTED_IN: [
                r'(\w+)\s+invested\s+(?:\$?\d+\s*(?:billion|million)?)?\s*(?:in)?\s+(\w+)',
            ],
        }
    
    def extract_relationships(
        self,
        text: str,
        entities: List[Entity],
        use_llm: bool = True
    ) -> List[Relationship]:
        """
        Extract relationships between entities.
        
        Args:
            text: Document text
            entities: Previously extracted entities
            use_llm: Whether to use LLM
        
        Returns:
            List of relationships
        """
        relationships = []
        entity_names = {e.name.lower(): e for e in entities}
        
        # Pattern-based extraction
        for rel_type, patterns in self.patterns.items():
            for pattern in patterns:
                matches = re.findall(pattern, text, re.IGNORECASE)
                for match in matches:
                    if len(match) >= 2:
                        source_name = match[0].lower()
                        target_name = match[1].lower()
                        
                        if source_name in entity_names and target_name in entity_names:
                            relationships.append(Relationship(
                                source_id=entity_names[source_name].id,
                                target_id=entity_names[target_name].id,
                                relation_type=rel_type,
                                evidence=text[:200]
                            ))
        
        # LLM-based extraction
        if use_llm and len(entities) >= 2:
            llm_rels = self._extract_with_llm(text, entities)
            relationships.extend(llm_rels)
        
        # Deduplicate
        seen = set()
        unique_rels = []
        for rel in relationships:
            key = (rel.source_id, rel.target_id, rel.relation_type)
            if key not in seen:
                seen.add(key)
                unique_rels.append(rel)
        
        self.logger.debug(f"Extracted {len(unique_rels)} relationships")
        return unique_rels
    
    def _extract_with_llm(self, text: str, entities: List[Entity]) -> List[Relationship]:
        """Use LLM for relationship extraction"""
        entity_list = ", ".join([e.name for e in entities[:20]])
        
        prompt = f"""Extract relationships between these entities from the text.

Entities: {entity_list}

Text: {text[:1500]}

Relationship types:
- competes_with, partners_with, acquired, invested_in
- subsidiary_of, supplies_to, employs, leads

Return format:
[{{"source": "Entity1", "target": "Entity2", "type": "relationship_type", "evidence": "brief quote"}}]

Return ONLY valid JSON array."""
        
        try:
            response = self.grok.generate(prompt, max_tokens=800)
            json_match = re.search(r'\[.*\]', response, re.DOTALL)
            if json_match:
                data = json.loads(json_match.group())
                relationships = []
                entity_map = {e.name.lower(): e.id for e in entities}
                
                for item in data:
                    source = item.get("source", "").lower()
                    target = item.get("target", "").lower()
                    
                    if source in entity_map and target in entity_map:
                        rel_type = self._map_relation(item.get("type", ""))
                        if rel_type:
                            relationships.append(Relationship(
                                source_id=entity_map[source],
                                target_id=entity_map[target],
                                relation_type=rel_type,
                                evidence=item.get("evidence", "")
                            ))
                return relationships
        except Exception as e:
            self.logger.debug(f"LLM relationship extraction failed: {e}")
        
        return []
    
    def _map_relation(self, rel_str: str) -> Optional[RelationType]:
        """Map string to RelationType"""
        mapping = {
            "competes_with": RelationType.COMPETES_WITH,
            "partners_with": RelationType.PARTNERS_WITH,
            "acquired": RelationType.ACQUIRED,
            "invested_in": RelationType.INVESTED_IN,
            "subsidiary_of": RelationType.SUBSIDIARY_OF,
            "supplies_to": RelationType.SUPPLIES_TO,
            "employs": RelationType.EMPLOYS,
            "leads": RelationType.LEADS,
            "reported": RelationType.REPORTED,
        }
        return mapping.get(rel_str.lower())


class KnowledgeGraph:
    """
    Knowledge graph storage and querying using NetworkX.
    
    Supports:
    - Entity and relationship storage
    - Subgraph extraction
    - Community detection (Louvain algorithm)
    - Path finding between entities
    """
    
    def __init__(self, persist_path: Optional[str] = None):
        self.logger = get_logger()
        self.graph = nx.Graph()
        self.entities: Dict[str, Entity] = {}
        self.persist_path = Path(persist_path) if persist_path else None
        
        if self.persist_path and self.persist_path.exists():
            self._load_graph()
    
    def add_entity(self, entity: Entity) -> None:
        """Add or update entity in graph"""
        if entity.id in self.entities:
            # Update mention count
            self.entities[entity.id].mention_count += 1
            self.entities[entity.id].source_chunks.extend(entity.source_chunks)
        else:
            self.entities[entity.id] = entity
            self.graph.add_node(
                entity.id,
                name=entity.name,
                type=entity.entity_type.value,
                **entity.attributes
            )
    
    def add_relationship(self, relationship: Relationship) -> None:
        """Add relationship to graph"""
        if relationship.source_id in self.entities and relationship.target_id in self.entities:
            # Add or update edge weight
            if self.graph.has_edge(relationship.source_id, relationship.target_id):
                self.graph[relationship.source_id][relationship.target_id]['weight'] += 1
            else:
                self.graph.add_edge(
                    relationship.source_id,
                    relationship.target_id,
                    relation=relationship.relation_type.value,
                    weight=relationship.weight,
                    evidence=relationship.evidence
                )
    
    def get_entity_subgraph(
        self,
        entity_ids: List[str],
        max_hops: int = 2
    ) -> nx.Graph:
        """
        Get subgraph around specified entities.
        
        Args:
            entity_ids: Starting entity IDs
            max_hops: Maximum hops from starting entities
        
        Returns:
            Subgraph containing relevant entities
        """
        nodes_to_include = set()
        
        for entity_id in entity_ids:
            if entity_id in self.graph:
                # BFS to find nodes within max_hops
                for node in nx.single_source_shortest_path_length(
                    self.graph, entity_id, cutoff=max_hops
                ):
                    nodes_to_include.add(node)
        
        return self.graph.subgraph(nodes_to_include).copy()
    
    def detect_communities(self) -> Dict[int, List[str]]:
        """
        Detect communities in the graph using Louvain algorithm.
        Used for global summarization queries.
        
        Returns:
            Dictionary mapping community ID to list of entity IDs
        """
        try:
            from networkx.algorithms.community import louvain_communities
            
            if len(self.graph.nodes()) < 2:
                return {0: list(self.graph.nodes())}
            
            communities = louvain_communities(self.graph, seed=42)
            return {i: list(comm) for i, comm in enumerate(communities)}
        except Exception as e:
            self.logger.warning(f"Community detection failed: {e}")
            return {0: list(self.graph.nodes())}
    
    def find_path(
        self,
        source_id: str,
        target_id: str
    ) -> Optional[List[str]]:
        """Find shortest path between two entities"""
        try:
            return nx.shortest_path(self.graph, source_id, target_id)
        except nx.NetworkXNoPath:
            return None
    
    def get_related_entities(
        self,
        entity_id: str,
        relation_type: Optional[RelationType] = None
    ) -> List[Tuple[str, str]]:
        """
        Get entities related to given entity.
        
        Returns:
            List of (entity_id, relation_type) tuples
        """
        if entity_id not in self.graph:
            return []
        
        related = []
        for neighbor in self.graph.neighbors(entity_id):
            edge_data = self.graph.get_edge_data(entity_id, neighbor)
            rel = edge_data.get('relation', 'related')
            
            if relation_type is None or rel == relation_type.value:
                related.append((neighbor, rel))
        
        return related
    
    def search_entities(
        self,
        query: str,
        entity_type: Optional[EntityType] = None,
        top_k: int = 10
    ) -> List[Entity]:
        """
        Search for entities matching query.
        
        Args:
            query: Search query
            entity_type: Filter by entity type
            top_k: Maximum results
        
        Returns:
            List of matching entities
        """
        query_lower = query.lower()
        matches = []
        
        for entity_id, entity in self.entities.items():
            if entity_type and entity.entity_type != entity_type:
                continue
            
            # Simple string matching - can be enhanced with embeddings
            if query_lower in entity.name.lower():
                matches.append((entity, 1.0))
            elif any(query_lower in str(v).lower() for v in entity.attributes.values()):
                matches.append((entity, 0.5))
        
        # Sort by match score and mention count
        matches.sort(key=lambda x: (-x[1], -x[0].mention_count))
        
        return [e for e, _ in matches[:top_k]]
    
    def search_relationships(
        self,
        query: str,
        top_k: int = 10
    ) -> List[Dict[str, str]]:
        """
        Search for relationships matching query.
        
        Args:
            query: Search query
            top_k: Maximum results
        
        Returns:
            List of matching relationships as dicts
        """
        query_lower = query.lower()
        matches = []
        
        for source, target, data in self.graph.edges(data=True):
            rel_type = data.get('relation', 'related')
            evidence = data.get('evidence', '')
            
            source_name = self.entities.get(source, Entity(source, source, EntityType.COMPANY)).name
            target_name = self.entities.get(target, Entity(target, target, EntityType.COMPANY)).name
            
            # Match on entity names or relation type
            if (query_lower in source_name.lower() or 
                query_lower in target_name.lower() or
                query_lower in rel_type.lower() or
                query_lower in evidence.lower()):
                matches.append({
                    'source': source_name,
                    'target': target_name,
                    'type': rel_type
                })
        
        return matches[:top_k]
    
    def get_all_entities(self) -> List[Dict[str, Any]]:
        """Get all entities as dictionaries"""
        return [e.to_dict() for e in self.entities.values()]
    
    def get_all_relationships(self) -> List[Dict[str, str]]:
        """Get all relationships as dictionaries"""
        relationships = []
        for source, target, data in self.graph.edges(data=True):
            source_name = self.entities.get(source, Entity(source, source, EntityType.COMPANY)).name
            target_name = self.entities.get(target, Entity(target, target, EntityType.COMPANY)).name
            relationships.append({
                'source': source_name,
                'target': target_name,
                'type': data.get('relation', 'related')
            })
        return relationships
    
    def get_stats(self) -> Dict[str, Any]:
        """Alias for get_statistics() - used by UI"""
        stats = self.get_statistics()
        return {
            'total_entities': stats.get('num_entities', 0),
            'total_relationships': stats.get('num_relationships', 0),
            'entity_types': stats.get('entity_types', {})
        }
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get graph statistics"""
        return {
            "num_entities": len(self.entities),
            "num_relationships": self.graph.number_of_edges(),
            "entity_types": dict(defaultdict(int, {
                t.value: sum(1 for e in self.entities.values() if e.entity_type == t)
                for t in EntityType
            })),
            "density": nx.density(self.graph) if len(self.graph) > 1 else 0,
            "num_communities": len(self.detect_communities())
        }
    
    def _save_graph(self) -> None:
        """Persist graph to disk"""
        if self.persist_path:
            self.persist_path.mkdir(parents=True, exist_ok=True)
            
            # Save entities
            entities_path = self.persist_path / "entities.json"
            with open(entities_path, 'w') as f:
                json.dump({k: v.to_dict() for k, v in self.entities.items()}, f)
            
            # Save graph
            graph_path = self.persist_path / "graph.json"
            data = nx.node_link_data(self.graph)
            with open(graph_path, 'w') as f:
                json.dump(data, f)
    
    def _load_graph(self) -> None:
        """Load graph from disk"""
        try:
            entities_path = self.persist_path / "entities.json"
            graph_path = self.persist_path / "graph.json"
            
            if entities_path.exists():
                with open(entities_path) as f:
                    data = json.load(f)
                    for k, v in data.items():
                        self.entities[k] = Entity(
                            id=v["id"],
                            name=v["name"],
                            entity_type=EntityType(v["type"]),
                            attributes=v.get("attributes", {}),
                            mention_count=v.get("mention_count", 1)
                        )
            
            if graph_path.exists():
                with open(graph_path) as f:
                    data = json.load(f)
                    self.graph = nx.node_link_graph(data)
        except Exception as e:
            self.logger.warning(f"Failed to load graph: {e}")


class GraphRAGService:
    """
    Main GraphRAG service integrating entity extraction, 
    knowledge graph, and graph-based retrieval.
    
    Usage:
        graph_rag = GraphRAGService()
        
        # Ingest documents
        graph_rag.ingest_document(document_text, source="report.pdf")
        
        # Query with graph context
        result = graph_rag.retrieve(
            query="How does TCS compete with Infosys?",
            mode="local"  # or "global" for summarization
        )
    """
    
    def __init__(
        self,
        persist_path: str = "./data/knowledge_graph",
        use_llm: bool = True
    ):
        self.logger = get_logger()
        self.entity_extractor = EntityExtractor()
        self.relationship_extractor = RelationshipExtractor()
        self.knowledge_graph = KnowledgeGraph(persist_path)
        self.use_llm = use_llm
        self.grok = get_grok_client()
        
        # Document chunk storage
        self.chunks: Dict[str, str] = {}
        
        self.logger.success("GraphRAG Service initialized")
    
    def ingest_document(
        self,
        text: str,
        source: str,
        chunk_size: int = 1000
    ) -> Dict[str, Any]:
        """
        Ingest document into knowledge graph.
        
        Args:
            text: Document text
            source: Document source identifier
            chunk_size: Size of text chunks
        
        Returns:
            Ingestion statistics
        """
        # Chunk document
        chunks = self._chunk_text(text, chunk_size)
        
        all_entities = []
        all_relationships = []
        
        for i, chunk in enumerate(chunks):
            chunk_id = f"{source}_chunk_{i}"
            self.chunks[chunk_id] = chunk
            
            # Extract entities
            entities = self.entity_extractor.extract_entities(chunk, use_llm=self.use_llm)
            for entity in entities:
                entity.source_chunks.append(chunk_id)
                self.knowledge_graph.add_entity(entity)
            all_entities.extend(entities)
            
            # Extract relationships
            relationships = self.relationship_extractor.extract_relationships(
                chunk, entities, use_llm=self.use_llm
            )
            for rel in relationships:
                rel.source_chunk = chunk_id
                self.knowledge_graph.add_relationship(rel)
            all_relationships.extend(relationships)
        
        # Persist graph
        self.knowledge_graph._save_graph()
        
        stats = {
            "chunks_processed": len(chunks),
            "entities_extracted": len(all_entities),
            "relationships_extracted": len(all_relationships),
            "graph_stats": self.knowledge_graph.get_statistics()
        }
        
        self.logger.info(f"Ingested document: {stats}")
        return stats
    
    def retrieve(
        self,
        query: str,
        mode: str = "local",  # "local" or "global"
        top_k: int = 5,
        max_hops: int = 2
    ) -> GraphRAGResult:
        """
        Retrieve information using graph-based RAG.
        
        Args:
            query: User query
            mode: "local" for entity-focused, "global" for summarization
            top_k: Number of entities to retrieve
            max_hops: Hops for subgraph extraction
        
        Returns:
            GraphRAGResult with entities, relationships, and context
        """
        if mode == "global":
            return self._global_retrieval(query)
        else:
            return self._local_retrieval(query, top_k, max_hops)
    
    def _local_retrieval(
        self,
        query: str,
        top_k: int,
        max_hops: int
    ) -> GraphRAGResult:
        """
        Local retrieval: Find entities matching query, then expand subgraph.
        Best for: "What is TCS revenue?" or "How does Infosys compare to TCS?"
        """
        # Find matching entities
        matching_entities = self.knowledge_graph.search_entities(query, top_k=top_k)
        
        if not matching_entities:
            # Try extracting entities from query
            query_entities = self.entity_extractor.extract_entities(query, use_llm=False)
            for qe in query_entities:
                matches = self.knowledge_graph.search_entities(qe.name, top_k=2)
                matching_entities.extend(matches)
        
        if not matching_entities:
            return GraphRAGResult(
                entities=[],
                relationships=[],
                subgraph=nx.Graph(),
                context_chunks=[],
                community_summaries=[],
                confidence=0.0
            )
        
        # Get subgraph around matching entities
        entity_ids = [e.id for e in matching_entities]
        subgraph = self.knowledge_graph.get_entity_subgraph(entity_ids, max_hops)
        
        # Get relationships from subgraph
        relationships = []
        for u, v, data in subgraph.edges(data=True):
            if data.get('relation'):
                rel_type = RelationType(data['relation']) if data['relation'] in [r.value for r in RelationType] else RelationType.COMPETES_WITH
                relationships.append(Relationship(
                    source_id=u,
                    target_id=v,
                    relation_type=rel_type,
                    evidence=data.get('evidence', '')
                ))
        
        # Get context chunks
        context_chunks = []
        for entity in matching_entities:
            for chunk_id in entity.source_chunks[:2]:
                if chunk_id in self.chunks:
                    context_chunks.append(self.chunks[chunk_id])
        
        # Calculate confidence
        confidence = min(1.0, len(matching_entities) / top_k * 0.5 + len(context_chunks) / 5 * 0.5)
        
        return GraphRAGResult(
            entities=matching_entities,
            relationships=relationships,
            subgraph=subgraph,
            context_chunks=context_chunks,
            community_summaries=[],
            confidence=confidence
        )
    
    def _global_retrieval(self, query: str) -> GraphRAGResult:
        """
        Global retrieval: Use community detection for summarization queries.
        Best for: "Summarize the IT sector landscape" or "What are the main themes?"
        """
        communities = self.knowledge_graph.detect_communities()
        
        # Generate community summaries
        community_summaries = []
        all_entities = []
        
        for comm_id, entity_ids in communities.items():
            comm_entities = [
                self.knowledge_graph.entities[eid] 
                for eid in entity_ids 
                if eid in self.knowledge_graph.entities
            ]
            
            if comm_entities:
                all_entities.extend(comm_entities[:5])
                summary = self._summarize_community(comm_entities, query)
                if summary:
                    community_summaries.append(summary)
        
        return GraphRAGResult(
            entities=all_entities,
            relationships=[],
            subgraph=self.knowledge_graph.graph,
            context_chunks=[],
            community_summaries=community_summaries,
            confidence=0.8 if community_summaries else 0.3
        )
    
    def _summarize_community(self, entities: List[Entity], query: str) -> str:
        """Generate summary for a community of entities"""
        entity_names = [e.name for e in entities[:10]]
        entity_types = [e.entity_type.value for e in entities[:10]]
        
        prompt = f"""Summarize this group of related entities in context of the query.

Query: {query}

Entities: {', '.join(entity_names)}
Types: {', '.join(entity_types)}

Write a 2-3 sentence summary of how these entities relate to the query."""
        
        try:
            return self.grok.generate(prompt, max_tokens=200)
        except Exception as e:
            self.logger.warning(f"Community summarization failed: {e}")
            return f"Related entities: {', '.join(entity_names[:5])}"
    
    def _chunk_text(self, text: str, chunk_size: int) -> List[str]:
        """Split text into chunks"""
        sentences = re.split(r'(?<=[.!?])\s+', text)
        chunks = []
        current_chunk = []
        current_size = 0
        
        for sentence in sentences:
            if current_size + len(sentence) > chunk_size and current_chunk:
                chunks.append(' '.join(current_chunk))
                current_chunk = []
                current_size = 0
            
            current_chunk.append(sentence)
            current_size += len(sentence)
        
        if current_chunk:
            chunks.append(' '.join(current_chunk))
        
        return chunks
    
    def get_graph_context(self, query: str) -> str:
        """
        Get graph-enhanced context for a query.
        Returns formatted string with entity and relationship information.
        """
        result = self.retrieve(query, mode="local")
        
        context_parts = []
        
        # Entity information
        if result.entities:
            context_parts.append("**Related Entities:**")
            for entity in result.entities[:5]:
                attrs = ", ".join(f"{k}: {v}" for k, v in entity.attributes.items() if v)
                context_parts.append(f"- {entity.name} ({entity.entity_type.value}){': ' + attrs if attrs else ''}")
        
        # Relationship information
        if result.relationships:
            context_parts.append("\n**Relationships:**")
            for rel in result.relationships[:5]:
                source = self.knowledge_graph.entities.get(rel.source_id)
                target = self.knowledge_graph.entities.get(rel.target_id)
                if source and target:
                    context_parts.append(f"- {source.name} → {rel.relation_type.value} → {target.name}")
        
        # Document context
        if result.context_chunks:
            context_parts.append("\n**Source Context:**")
            for chunk in result.context_chunks[:3]:
                context_parts.append(chunk[:500] + "...")
        
        return "\n".join(context_parts)


# Singleton instance
_graph_rag_instance: Optional[GraphRAGService] = None


def get_graph_rag_service() -> GraphRAGService:
    """Get or create GraphRAG service singleton"""
    global _graph_rag_instance
    if _graph_rag_instance is None:
        _graph_rag_instance = GraphRAGService()
    return _graph_rag_instance
