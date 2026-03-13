# Financial Research Agent - Take-Home Submission

> **Delaware Junior AI Engineer Assignment**  
> **Approach:** Option B - Agentic Workflow  
> **Domain:** Financial Research & Analysis

---

## Quick Start (< 2 minutes)

```powershell
# 1. Clone & setup
git clone <repo-url>
cd financial-research-agent
python -m venv venv
venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure API key
copy .env.example .env
# Edit .env and add: XAI_API_KEY=your_key_here

# 4. Run the agent
python src/main.py --query "Analyze TCS financial performance"
```

---

## 1. Business Problem

**Problem:** Financial analysts spend 60-70% of their time gathering and synthesizing information from multiple sources. Traditional search returns documents, not answers.

**Solution:** An intelligent agent that conducts deep, iterative research across multiple financial sources and synthesizes comprehensive, source-attributed answers.

**Domain:** Financial Services (IT & Pharma sectors)

---

## 2. System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    ORCHESTRATOR AGENT                        │
│              (Query Classification & Routing)                │
└──────────────────────────┬──────────────────────────────────┘
                           │
          ┌────────────────┼────────────────┐
          ▼                ▼                ▼
    ┌──────────┐    ┌──────────┐    ┌──────────┐
    │ IT Agent │    │ Pharma   │    │ General  │
    │          │    │ Agent    │    │ Research │
    └────┬─────┘    └────┬─────┘    └────┬─────┘
         └───────────────┼───────────────┘
                         ▼
         ┌───────────────────────────────┐
         │     LANGGRAPH STATE MACHINE   │
         │  (Iterative Research Loop)    │
         │                               │
         │  ┌─────────────────────────┐  │
         │  │  ReAct Loop (5-30 iter) │  │
         │  │  Thought → Action → Obs │  │
         │  └─────────────────────────┘  │
         └───────────────┬───────────────┘
                         │
      ┌──────────────────┼──────────────────┐
      ▼                  ▼                  ▼
┌───────────┐    ┌──────────────┐    ┌───────────┐
│ RAG       │    │ Web Search   │    │ GraphRAG  │
│ (ChromaDB)│    │ (Tavily)     │    │ (NetworkX)│
└───────────┘    └──────────────┘    └───────────┘
      │                  │                  │
      └──────────────────┼──────────────────┘
                         ▼
              ┌────────────────────┐
              │   Grok AI (xAI)    │
              │   LLM Synthesis    │
              └────────────────────┘
```

### Core Components

| Component | File | Purpose |
|-----------|------|---------|
| Orchestrator | `src/agents/orchestrator.py` | Routes queries to sector agents |
| Research Agent | `src/agents/research_agent.py` | Deep iterative research |
| RAG Service | `src/services/rag_service.py` | Vector retrieval |
| Agentic RAG | `src/services/agentic_rag_service.py` | Multi-stage RAG with ReAct |
| GraphRAG | `src/services/graph_rag_service.py` | Knowledge graph retrieval |
| Evaluation | `src/evaluation/` | RAG quality metrics |

---

## 3. Key Technical Decisions

### LLM Selection: Grok AI (xAI)

| Factor | Decision | Rationale |
|--------|----------|-----------|
| Model | `grok-4-1-fast-reasoning` | Built-in chain-of-thought |
| Cost | Lower than GPT-4 | Better for iterative loops |
| API | OpenAI-compatible | Easy integration |
| Context | 128K tokens | Sufficient for research |

**Trade-off:** Less ecosystem tooling than OpenAI, but better cost-efficiency for multi-step research.

### Vector Database: ChromaDB

| Factor | Decision | Rationale |
|--------|----------|-----------|
| Storage | Local SQLite | Runs on laptop, no cloud |
| Setup | Zero config | `pip install chromadb` |
| Scale | ~1M documents | Sufficient for POC |

**Trade-off:** Not distributed, but meets "run locally" requirement perfectly.

### Chunking Strategy: Semantic + Structural

```python
# From src/services/agentic_rag_service.py
class SemanticChunker:
    chunk_sizes = {
        'fact': (150, 300),      # Financial facts
        'concept': (400, 800),   # Explanations
        'citation': (200, 400),  # Source quotes
        'analysis': (500, 1000), # Analytical text
    }
```

**Why:** Fixed-size chunks break mid-sentence. Semantic chunks preserve meaning and citation context.

### Framework: LangGraph (not LangChain)

| Factor | LangGraph | LangChain |
|--------|-----------|-----------|
| Cyclic workflows | ✅ Native | ❌ Linear |
| State management | ✅ Built-in | Manual |
| Multi-agent | ✅ First-class | Workarounds |

**Why:** Research requires iterative loops (10-30 steps). LangGraph handles cycles natively.

---

## 4. Production Success Metrics

### Evaluation Suite (`src/evaluation/`)

```powershell
# Run evaluation
python run_evaluation.py --mock
```

| Metric | What it Measures | Target |
|--------|------------------|--------|
| **Faithfulness** | Answer grounded in context | > 0.85 |
| **Answer Relevance** | Addresses the question | > 0.80 |
| **Context Precision** | Retrieved docs relevant | > 0.70 |
| **Context Recall** | Context covers ground truth | > 0.70 |
| **Answer Correctness** | Matches expected answer | > 0.75 |

### Production Monitoring

| Metric | Target | How Measured |
|--------|--------|--------------|
| Latency P95 | < 30s | Logging timestamps |
| Error Rate | < 1% | Exception tracking |
| User Satisfaction | > 4/5 | Feedback survey |

---

## 5. Demo Examples

### Example 1: Company Analysis

```powershell
python src/main.py --query "Analyze TCS financial performance and competitive position"
```

**Output:** Structured report with revenue, margins, competitor comparison, sourced from web search + RAG.

### Example 2: Sector Comparison

```powershell
python src/main.py --query "Compare Indian IT services companies: TCS vs Infosys vs Wipro"
```

**Output:** Comparative analysis with metrics table, trend analysis, and source attribution.

### Example 3: GraphRAG Query

```python
from src.services import get_graph_rag_service

graph_rag = get_graph_rag_service()
graph_rag.ingest_document(financial_report_text, source="annual_report")
result = graph_rag.retrieve("How does TCS compete with Infosys?")
print(result.entities, result.relationships)
```

---

## 6. Code Quality

### Project Structure

```
src/
├── agents/           # Agentic components
│   ├── orchestrator.py
│   ├── research_agent.py
│   └── ...
├── services/         # Core services
│   ├── rag_service.py
│   ├── agentic_rag_service.py
│   ├── graph_rag_service.py
│   └── ...
├── evaluation/       # Metrics & testing
│   ├── metrics.py
│   └── rag_evaluator.py
├── config/           # Settings
└── utils/            # Helpers
```

### Testing

```powershell
# Run all tests
pytest tests/ -v

# Run specific test suites
pytest tests/test_evaluation.py -v
pytest tests/test_graph_rag.py -v
```

---

## 7. Technical Constraints Compliance

| Constraint | Status | Implementation |
|------------|--------|----------------|
| ✅ Runs locally | Yes | ChromaDB + local embeddings |
| ✅ No heavy UI | Yes | CLI-only (`python src/main.py`) |
| ✅ Standard laptop | Yes | ~4GB RAM, no GPU required |
| ✅ Env configuration | Yes | `.env` file for API keys |

---

## 8. What I Would Add Next

1. **Streaming responses** — Real-time answer generation
2. **Fine-tuned embeddings** — Domain-specific financial embeddings
3. **Caching layer** — Redis for repeated queries
4. **Async processing** — Parallel retrieval from multiple sources

---

## Files for Review

| File | Purpose |
|------|---------|
| `ADR.md` | Architecture Decision Record (2-3 pages) |
| `src/main.py` | CLI entry point |
| `src/agents/orchestrator.py` | Main agent logic |
| `src/services/agentic_rag_service.py` | Multi-stage RAG |
| `src/services/graph_rag_service.py` | GraphRAG implementation |
| `src/evaluation/` | Evaluation metrics |
| `run_evaluation.py` | Evaluation runner |

---

**Author:** [Your Name]  
**Date:** March 2026  
**Time Spent:** ~3 hours
