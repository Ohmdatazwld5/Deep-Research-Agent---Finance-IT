# Architecture Decision Record (ADR)
## Financial Deep Research Agent

**Version:** 1.0  
**Date:** March 2026  
**Status:** Accepted  
**Author:** [Your Name]

---

## 1. Executive Summary

This document records the key architectural decisions made in building the Financial Deep Research Agent, an AI-powered system for conducting comprehensive financial research using Retrieval-Augmented Generation (RAG) and agentic workflows.

**Core Approach:** Agentic RAG Workflow (Option B)

---

## 2. Business Problem

### Problem Statement
Financial analysts spend 60-70% of their time gathering and synthesizing information from disparate sources. Traditional search tools return documents, not answers, forcing manual synthesis of findings.

### Solution
Build an intelligent agent that:
- Conducts deep, iterative research (10-30 steps)
- Synthesizes information from multiple financial sources
- Provides programmatic calculations (not LLM hallucinations)
- Generates comprehensive, source-attributed reports

---

## 3. Key Technical Decisions

### 3.1 LLM Selection: Grok AI (xAI)

**Decision:** Use Grok-4.1-fast-reasoning as the primary LLM.

**Rationale:**
| Factor | Grok | GPT-4 | Claude |
|--------|------|-------|--------|
| Cost | Lower | Higher | Higher |
| Speed | Faster (reasoning mode) | Moderate | Moderate |
| Context Window | 128K | 128K | 200K |
| Financial Knowledge | Strong (real-time via X) | Strong | Strong |
| API Availability | OpenAI-compatible | Standard | Standard |

**Trade-offs:**
- ✅ Cost-effective for research loops (10-30 iterations)
- ✅ Built-in reasoning capabilities (chain-of-thought)
- ✅ Real-time information access
- ⚠️ Less ecosystem tooling than OpenAI
- ⚠️ Newer model, less community experience

**Alternative Considered:** OpenAI GPT-4 was considered but rejected due to higher costs for iterative research workflows.

### 3.2 Vector Database: ChromaDB

**Decision:** Use ChromaDB for vector storage with local persistence.

**Rationale:**
| Factor | ChromaDB | Pinecone | Qdrant | Weaviate |
|--------|----------|----------|---------|----------|
| Local-first | ✅ Yes | ❌ Cloud | ✅ Yes | ✅ Yes |
| Setup Complexity | Low | Low | Medium | High |
| Cost | Free | Paid | Free | Free |
| Production Ready | Yes | Yes | Yes | Yes |
| Python Native | ✅ | ✅ | ✅ | ⚠️ |

**Trade-offs:**
- ✅ Zero infrastructure setup (SQLite backend)
- ✅ Runs entirely on local machine (requirement)
- ✅ Easy migration to Pinecone if needed
- ⚠️ Not distributed (single-machine only)
- ⚠️ Performance ceiling at ~1M documents

**Why not Pinecone?** Requirement to run locally without cloud dependencies.

### 3.3 Chunking Strategy: Semantic + Structural Hybrid

**Decision:** Implement multi-strategy chunking with semantic awareness.

**Implementation:**
```
┌─────────────────────────────────────────────────────┐
│              SEMANTIC CHUNKING PIPELINE              │
├─────────────────────────────────────────────────────┤
│  1. Section Detection (headers, numbered lists)     │
│  2. Citation Preservation (keep citations intact)   │
│  3. Content Classification (fact/concept/analysis)  │
│  4. Variable Chunk Sizes by Content Type:           │
│     - Facts: 150-300 tokens                         │
│     - Concepts: 400-800 tokens                      │
│     - Analysis: 500-1000 tokens                     │
│  5. Entity Extraction (companies, metrics)          │
└─────────────────────────────────────────────────────┘
```

**Rationale:**
| Strategy | Pros | Cons |
|----------|------|------|
| Fixed-size | Simple, predictable | Breaks mid-sentence |
| Recursive | Better boundaries | No semantic awareness |
| **Semantic** | Context-aware, preserves meaning | More complex |

**Trade-offs:**
- ✅ Preserves citation context (crucial for financial documents)
- ✅ Better retrieval accuracy for factual queries
- ✅ Entity-aware for company/metric searches
- ⚠️ Higher processing overhead
- ⚠️ Requires content classification model

### 3.4 Framework: LangGraph (not LangChain)

**Decision:** Use LangGraph for workflow orchestration with LangChain components.

**Rationale:**
| Factor | LangGraph | LangChain | LlamaIndex | Custom |
|--------|-----------|-----------|------------|--------|
| State Management | ✅ Built-in | ⚠️ Manual | ⚠️ Manual | Manual |
| Cyclic Workflows | ✅ Native | ❌ | ❌ | ✅ |
| Debugging | ✅ Visualizable | ⚠️ | ⚠️ | Manual |
| Multi-Agent | ✅ First-class | ⚠️ | ⚠️ | Manual |
| Learning Curve | Medium | Low | Medium | High |

**Why LangGraph over LangChain?**
- Research requires **iterative loops** (10-30 steps) — LangGraph handles cycles natively
- Multi-agent orchestration (IT agent, Pharma agent) — LangGraph's StateGraph is ideal
- Need checkpointing for long-running research — LangGraph provides this

**Architecture:**
```
┌────────────────────────────────────────────────────────────┐
│                    LANGGRAPH WORKFLOW                       │
├────────────────────────────────────────────────────────────┤
│                                                             │
│    [START] → [Classify Query] → [Route to Sector Agent]   │
│                    │                     │                  │
│                    ▼                     ▼                  │
│            ┌──────────────┐    ┌──────────────┐            │
│            │  IT Agent    │    │ Pharma Agent │            │
│            └──────┬───────┘    └──────┬───────┘            │
│                   └────────┬──────────┘                     │
│                            ▼                                │
│               [Research Loop] ◄────────┐                   │
│                     │                   │                   │
│                     ▼                   │                   │
│              [Check Confidence]         │                   │
│               /          \              │                   │
│         [< 0.8]        [≥ 0.8]         │                   │
│            │               │            │                   │
│            ▼               ▼            │                   │
│       [Continue]    [Generate Report]  │                   │
│            │                            │                   │
│            └────────────────────────────┘                   │
│                                                             │
└────────────────────────────────────────────────────────────┘
```

### 3.5 Retrieval Strategy: Multi-Stage Agentic RAG

**Decision:** Implement ReAct-style multi-stage retrieval with contrastive evidence.

**Pipeline:**
```
Stage 1: BROAD SEARCH
├── Top-20 documents
├── Semantic similarity
└── Build initial context

Stage 2: FOCUSED SEARCH  
├── Top-10 documents
├── Query refinement based on Stage 1
└── Fill knowledge gaps

Stage 3: CONTRASTIVE SEARCH
├── Find opposing viewpoints
├── Supporting + Opposing evidence
└── Balanced perspective

Stage 4: VALIDATION
├── Final verification
├── Confidence scoring
└── Source quality check
```

**Trade-offs:**
- ✅ Higher answer quality (multi-perspective)
- ✅ Built-in fact validation
- ✅ Reduces hallucination through evidence verification
- ⚠️ Higher latency (multiple retrieval passes)
- ⚠️ More LLM calls = higher cost

---

## 4. Evaluation Strategy

### Metrics Implemented

| Metric | What it Measures | Weight |
|--------|------------------|--------|
| **Faithfulness** | Answer grounded in context | 30% |
| **Answer Relevance** | Answer addresses question | 25% |
| **Context Precision** | Retrieved docs are relevant | 20% |
| **Context Recall** | Context covers ground truth | 15% |
| **Answer Correctness** | Answer matches expected | 10% |

### Production Success Criteria

| Metric | Target | Measurement |
|--------|--------|-------------|
| Faithfulness | > 0.85 | Automated eval |
| Answer Relevance | > 0.80 | Automated eval |
| User Satisfaction | > 4.0/5.0 | Survey |
| Latency P95 | < 30s | Monitoring |
| Error Rate | < 1% | Logging |

---

## 5. Trade-offs Considered

### Accuracy vs. Speed

**Decision:** Prioritize accuracy for financial research.

- Financial decisions have high stakes — correctness matters more than speed
- Implemented caching to amortize latency for repeated queries
- Background research mode for non-urgent queries

### Completeness vs. Simplicity

**Decision:** Build comprehensive system, but modular.

- Each component can be used independently (RAG, agents, evaluation)
- Clear interfaces between modules
- Can strip down for simpler use cases

### Local vs. Cloud

**Decision:** Local-first with cloud-optional.

- ChromaDB runs locally
- Can swap to Pinecone for production scale
- LLM API is the only external dependency

---

## 6. What I Would Add Next

1. **Streaming Responses** — Real-time answer generation
2. **Fine-tuned Embeddings** — Domain-specific embedding model
3. **Caching Layer** — Redis for repeated queries
4. **User Feedback Loop** — Continuous improvement from corrections
5. **Async Processing** — Parallel retrieval from multiple sources

> **Note:** GraphRAG has been implemented in `src/services/graph_rag_service.py`

---

## 7. Lessons Learned

1. **ReAct loops need exit conditions** — Without confidence thresholds, loops run forever
2. **Chunking matters more than embedding model** — Bad chunks kill retrieval
3. **Contrastive evidence improves factuality** — Find opposing views, reduce bias
4. **Evaluation is hard** — Ground truth is expensive to create

---

## 8. Conclusion

The Financial Deep Research Agent demonstrates a production-ready agentic RAG system optimized for financial domain questions. Key innovations include:

- Multi-stage retrieval with confidence-based iteration
- Semantic chunking that preserves financial document structure
- Contrastive RAG for balanced, verified answers
- Comprehensive evaluation suite for continuous monitoring

The system runs entirely locally while achieving enterprise-grade research quality.

---

**Document Version History:**
| Version | Date | Changes |
|---------|------|---------|
| 1.0 | March 2026 | Initial ADR |
