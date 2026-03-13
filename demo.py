"""
Demo Script - Financial Research Agent
Demonstrates core capabilities without requiring full infrastructure.

Run: python demo.py
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))


def demo_evaluation_suite():
    """Demonstrate the evaluation suite"""
    print("\n" + "="*60)
    print("DEMO 1: RAG EVALUATION SUITE")
    print("="*60)
    
    from src.evaluation import RAGEvaluator
    
    evaluator = RAGEvaluator()
    
    # Sample evaluation
    result = evaluator.evaluate(
        query="What is TCS revenue in FY2023?",
        answer="TCS reported revenue of $25 billion in FY2023, with 8% year-over-year growth.",
        contexts=[
            "TCS FY2023 Results: Total revenue reached $25 billion, up 8% YoY.",
            "TCS remains India's largest IT services company."
        ],
        ground_truth="TCS revenue in FY2023 was $25 billion with 8% growth."
    )
    
    print("\nQuery:", result.query)
    print("\nMetrics:")
    print(f"  Faithfulness:      {result.faithfulness.score:.3f}")
    print(f"  Answer Relevance:  {result.answer_relevance.score:.3f}")
    print(f"  Context Precision: {result.context_precision.score:.3f}")
    print(f"  Context Recall:    {result.context_recall.score:.3f}")
    print(f"  Answer Correct:    {result.answer_correctness.score:.3f}")
    print(f"\n  OVERALL SCORE:     {result.overall_score:.3f}")


def demo_graph_rag():
    """Demonstrate GraphRAG capabilities"""
    print("\n" + "="*60)
    print("DEMO 2: GRAPHRAG - KNOWLEDGE GRAPH EXTRACTION")
    print("="*60)
    
    try:
        from src.services.graph_rag_service import GraphRAGService
        import tempfile
        
        with tempfile.TemporaryDirectory() as tmpdir:
            graph_rag = GraphRAGService(persist_path=tmpdir, use_llm=False)
            
            # Sample financial document
            document = """
            TCS Financial Report Q3 2024:
            Revenue: $7.5 billion, up 5% YoY
            Operating Margin: 24.3%
            Employee Count: 614,000
            
            TCS competes with Infosys and Wipro in the IT services market.
            Infosys reported revenue of $4.6 billion for Q3 2024.
            
            The Indian IT sector continues to grow driven by digital transformation.
            TCS and Infosys are the market leaders with combined 40% market share.
            """
            
            # Ingest document
            stats = graph_rag.ingest_document(document, source="q3_report")
            
            print("\nDocument Ingestion:")
            print(f"  Chunks processed: {stats['chunks_processed']}")
            print(f"  Entities extracted: {stats['entities_extracted']}")
            print(f"  Relationships found: {stats['relationships_extracted']}")
            
            # Query the graph
            result = graph_rag.retrieve("Compare TCS and Infosys", mode="local")
            
            print("\nGraph Query: 'Compare TCS and Infosys'")
            print(f"  Entities found: {len(result.entities)}")
            for entity in result.entities[:5]:
                print(f"    - {entity.name} ({entity.entity_type.value})")
            
            print(f"  Confidence: {result.confidence:.2f}")
    except ImportError as e:
        # Show conceptual demo if dependencies missing
        print(f"\n  (Full demo requires: pip install chromadb)")
        print("""
  GraphRAG Concept Demonstrated:
  
  ┌─────────────────────────────────────────────────────────────┐
  │  INPUT: Financial Document                                  │
  │  "TCS competes with Infosys... Revenue $7.5B..."           │
  └─────────────────────┬───────────────────────────────────────┘
                        ▼
  ┌─────────────────────────────────────────────────────────────┐
  │  ENTITY EXTRACTION                                          │
  │  - TCS (company)                                            │
  │  - Infosys (company)                                        │
  │  - $7.5B (money)                                            │
  │  - Q3 2024 (date)                                           │
  └─────────────────────┬───────────────────────────────────────┘
                        ▼
  ┌─────────────────────────────────────────────────────────────┐
  │  RELATIONSHIP EXTRACTION                                    │
  │  TCS ──competes_with──▶ Infosys                            │
  │  TCS ──reported──▶ $7.5B revenue                           │
  └─────────────────────┬───────────────────────────────────────┘
                        ▼
  ┌─────────────────────────────────────────────────────────────┐
  │  KNOWLEDGE GRAPH (NetworkX)                                 │
  │       ┌─────┐                                               │
  │       │ TCS │◄────competes_with─────┐                      │
  │       └──┬──┘                       │                       │
  │          │                    ┌─────┴───┐                   │
  │      reported                 │ Infosys │                   │
  │          │                    └─────────┘                   │
  │          ▼                                                  │
  │     ┌────────┐                                              │
  │     │ $7.5B  │                                              │
  │     └────────┘                                              │
  └─────────────────────────────────────────────────────────────┘
        """)


def demo_semantic_chunking():
    """Demonstrate semantic chunking"""
    print("\n" + "="*60)
    print("DEMO 3: SEMANTIC CHUNKING STRATEGY")
    print("="*60)
    
    # Show the chunking strategy conceptually (no external deps)
    print("""
  Semantic Chunking Strategy:
  
  Instead of fixed-size chunks that break mid-sentence, we use
  content-aware chunking that preserves meaning and citations.
  
  ┌─────────────────────────────────────────────────────────────┐
  │  CONTENT TYPE        │  CHUNK SIZE    │  WHY                │
  ├──────────────────────┼────────────────┼─────────────────────┤
  │  Facts               │  150-300 chars │  Short, precise     │
  │  Concepts            │  400-800 chars │  Need context       │
  │  Citations           │  200-400 chars │  Preserve source    │
  │  Analysis            │  500-1000 chars│  Reasoning chains   │
  └─────────────────────────────────────────────────────────────┘
  
  Example Document:
  ┌───────────────────────────────────────────────────────────┐
  │ "# Financial Analysis                                     │
  │                                                           │
  │  Revenue reached $25B in FY2023. [FACT]                  │
  │                                                           │
  │  However, growth is slowing due to market                │
  │  saturation. This suggests pivot needed. [ANALYSIS]      │
  │                                                           │
  │  According to Smith (2024), margins... [CITATION]"       │
  └───────────────────────────────────────────────────────────┘
                            ▼
  ┌───────────────────────────────────────────────────────────┐
  │  Chunk 1 (FACT):     "Revenue reached $25B in FY2023"    │
  │  Chunk 2 (ANALYSIS): "However, growth is slowing..."    │
  │  Chunk 3 (CITATION): "According to Smith (2024)..."     │
  └───────────────────────────────────────────────────────────┘
  
  Benefits:
  ✓ Preserves citation context (crucial for financial docs)
  ✓ Better retrieval accuracy for factual queries
  ✓ Entity-aware boundaries (companies, metrics)
    """)
    
    # Try to run actual chunking if available
    try:
        from src.services.agentic_rag_service import SemanticChunker
        
        chunker = SemanticChunker()
        document = """
        # Financial Analysis: TCS Performance
        
        ## Key Metrics
        Revenue reached $25 billion in FY2023. Operating margin stood at 25%.
        
        ## Analysis
        However, the growth rate is slowing. This suggests market saturation.
        """
        
        chunks = chunker.chunk_document(document, preserve_citations=True)
        print(f"\n  Live Demo: Document chunked into {len(chunks)} chunks")
        for i, (text, meta) in enumerate(chunks[:3], 1):
            print(f"    Chunk {i}: {meta.chunk_type} - {text[:50]}...")
    except ImportError:
        print("  (Live demo requires dependencies)")


def demo_agentic_workflow():
    """Demonstrate the agentic workflow concept"""
    print("\n" + "="*60)
    print("DEMO 4: AGENTIC WORKFLOW (ReAct Loop)")
    print("="*60)
    
    print("""
    ReAct (Reasoning + Acting) Loop:
    
    ┌─────────────────────────────────────────────────────────────┐
    │  ITERATION 1                                                 │
    │  ────────────────────────────────────────────────────────── │
    │  THOUGHT: Initial search for query. Using broad retrieval.  │
    │  ACTION:  broad_search                                       │
    │  OBSERVE: Retrieved 20 documents. Confidence: 0.45          │
    ├─────────────────────────────────────────────────────────────┤
    │  ITERATION 2                                                 │
    │  ────────────────────────────────────────────────────────── │
    │  THOUGHT: Low confidence - query may be too vague.          │
    │  ACTION:  refined_focused_search                             │
    │  OBSERVE: Retrieved 10 documents. Confidence: 0.65          │
    ├─────────────────────────────────────────────────────────────┤
    │  ITERATION 3                                                 │
    │  ────────────────────────────────────────────────────────── │
    │  THOUGHT: Moderate confidence - getting contrastive views.  │
    │  ACTION:  contrastive_search                                 │
    │  OBSERVE: Found supporting + opposing evidence. Conf: 0.82  │
    ├─────────────────────────────────────────────────────────────┤
    │  ✅ CONVERGED: Confidence 0.82 >= threshold 0.80            │
    │  Total documents retrieved: 35                               │
    │  Reasoning chain: 3 iterations                               │
    └─────────────────────────────────────────────────────────────┘
    """)
    
    print("This iterative approach ensures:")
    print("  ✓ Thorough coverage (multiple retrieval passes)")
    print("  ✓ Quality assurance (confidence scoring)")
    print("  ✓ Balanced perspective (contrastive evidence)")
    print("  ✓ Transparency (reasoning chain is logged)")


def main():
    """Run all demos"""
    print("\n" + "="*60)
    print("FINANCIAL RESEARCH AGENT - CAPABILITY DEMO")
    print("="*60)
    print("\nThis demo showcases the core capabilities:")
    print("  1. RAG Evaluation Suite (metrics)")
    print("  2. GraphRAG (knowledge graph)")
    print("  3. Semantic Chunking")
    print("  4. Agentic Workflow (ReAct)")
    
    demo_evaluation_suite()
    demo_graph_rag()
    demo_semantic_chunking()
    demo_agentic_workflow()
    
    print("\n" + "="*60)
    print("DEMO COMPLETE")
    print("="*60)
    print("\nFor full agent usage:")
    print("  python src/main.py --query 'Your research query'")
    print("\nFor evaluation:")
    print("  python run_evaluation.py --mock")
    print("")


if __name__ == "__main__":
    main()
