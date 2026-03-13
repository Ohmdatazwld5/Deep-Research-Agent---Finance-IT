# Agentic RAG - Quick Reference Guide

## 🚀 Quick Start

### Use Agentic RAG in Your Research

The Agentic RAG system is **automatically integrated** into the research agent. Just run a query and it will use advanced retrieval automatically!

```bash
# Start Streamlit
python -m streamlit run streamlit_app.py

# Test query
"Analyze Sun Pharma's drug pipeline and patent cliff risks"
```

---

## 📊 What You'll See

### In Terminal Logs:
```
🤖 Using Agentic RAG with ReAct iterative retrieval...

📊 Agentic RAG Results:
   • Documents Retrieved: 15
   • Confidence Score: 87.00%
   • ReAct Iterations: 3
   • Evidence Breakdown:
     - Supporting: 9
     - Opposing: 4
     - Neutral: 2
     - Avg Quality: 0.82
     - Unique Sources: 11
   
   🧠 Thought 1: I need to find relevant information about: [query]
   🧠 Action 1: broad_search
   🧠 Observation 1: Retrieved 10 documents. Total: 10
   🧠 Confidence 1: 45.00%
   ...
```

### In Generated Report:
```markdown
## 🤖 Agentic RAG Intelligence

### RAG Iteration 1

**Confidence Score:** 87.00%
**Documents Retrieved:** 15
**ReAct Iterations:** 3

**Evidence Composition:**
- ✅ Supporting Evidence: 9 documents
- ⚠️ Opposing Evidence: 4 documents
- ➖ Neutral Evidence: 2 documents
- 📊 Average Quality Score: 0.82/1.0
- 🔗 Unique Sources: 11

**ReAct Reasoning Chain:**
[Full reasoning chain showing thought process]

✅ **High-quality evidence** with citations and factual content.
📊 **Balanced perspective achieved** - found both supporting and opposing evidence.
```

---

## 🎯 Key Features at a Glance

| Feature | What It Does | Why It Matters |
|---------|-------------|----------------|
| **Multi-Stage** | Retrieves in 3 stages: broad → focused → validation | Comprehensive coverage |
| **Contrastive** | Finds supporting AND opposing evidence | Avoids confirmation bias |
| **ReAct Loop** | Keeps searching until confident | Ensures quality |
| **Confidence Score** | 0-100% confidence in evidence | Know when to trust results |
| **Smart Chunking** | Chunks by content type (facts/analysis/citations) | Preserves context |
| **Quality Scoring** | 3 dimensions: relevance, recency, quality | Best sources first |

---

## 🔧 Configuration Quick Reference

### Adjust Confidence Threshold
```python
# In src/services/agentic_rag_service.py line 345

# Default: 80% confidence required
self.confidence_threshold = 0.80

# Faster (less thorough): 70%
self.confidence_threshold = 0.70

# More thorough: 85%
self.confidence_threshold = 0.85
```

### Adjust Iteration Limits
```python
# In src/services/agentic_rag_service.py line 347

# Default: 5 iterations max
self.max_iterations = 5

# Faster: 3 iterations
self.max_iterations = 3

# Deeper: 7 iterations
self.max_iterations = 7
```

### Adjust Chunk Sizes
```python
# In src/services/agentic_rag_service.py lines 84-89

# Default chunk sizes
chunk_sizes = {
    'fact': (150, 300),      # Short factual statements
    'concept': (400, 800),   # Conceptual explanations
    'citation': (200, 400),  # Citations with context
    'analysis': (500, 1000), # Analytical sections
}

# Larger chunks for more context
chunk_sizes = {
    'fact': (200, 400),
    'concept': (500, 1000),
    'citation': (300, 500),
    'analysis': (700, 1200),
}
```

---

## 📈 Understanding Confidence Scores

### Confidence Level Interpretation:

| Score | Level | Meaning | Action |
|-------|-------|---------|--------|
| **0-40%** | ❌ Low | Insufficient evidence | Need more research |
| **40-70%** | ⚠️ Moderate | Acceptable but gaps | Consider additional searches |
| **70-85%** | ✅ High | Reliable evidence base | Proceed with confidence |
| **85-100%** | 🎯 Exceptional | Comprehensive coverage | Outstanding quality |

### Confidence Factors:
```
Total Confidence = (up to 100%)
  • Document Count: 30% max (more docs = higher confidence)
  • Quality Score: 40% max (citations, facts = higher quality)
  • Source Diversity: 20% max (more unique sources = better)
  • Evidence Coverage: 10% max (both perspectives = bonus)
```

---

## 🎓 Usage Patterns

### Pattern 1: Full Pipeline (Recommended)
```python
# Uses all features: multi-stage + ReAct + contrastive
results = agentic_rag.retrieve_with_full_pipeline(
    query="Your query here",
    use_contrastive=True,
    use_react=True
)
```

### Pattern 2: ReAct Only
```python
# Iterative retrieval without contrastive search
docs, state = agentic_rag.retrieve_with_react(
    query="Your query here",
    max_iterations=5,
    confidence_threshold=0.80
)
```

### Pattern 3: Contrastive Only
```python
# Get both supporting and opposing evidence
docs = agentic_rag._contrastive_retrieval(
    query="Your query here",
    top_k=5
)
```

### Pattern 4: Single-Stage
```python
# Simple multi-stage without iterations
docs = agentic_rag._multi_stage_retrieval(
    query="Your query here",
    stage=RetrievalStage.BROAD,
    top_k=10
)
```

---

## 🔍 Interpreting Evidence Types

### Evidence Type Labels:

- **✅ SUPPORTING:** Confirms or supports the query hypothesis
  - Example: "R&D spending increased 15% in 2024"
  
- **⚠️ OPPOSING:** Contradicts or challenges the query hypothesis
  - Example: "Real R&D spending flat after inflation adjustment"
  
- **➖ NEUTRAL:** Provides context without clear support/opposition
  - Example: "Pharmaceutical industry overview and background"

### Ideal Evidence Mix:
```
Best case: Both supporting AND opposing evidence
✅ 9 supporting + ⚠️ 4 opposing = Balanced, credible analysis

Warning: Only supporting or only opposing
✅ 10 supporting + ⚠️ 0 opposing = Potential confirmation bias
```

---

## 🎯 Troubleshooting

### Issue: Low Confidence Scores

**Problem:** Confidence stuck at 40-50%

**Solutions:**
1. Increase `max_iterations` to allow more searches
2. Lower `confidence_threshold` if 40-50% is acceptable for your use case
3. Check if documents exist in vector database (`get_stats()`)
4. Add more documents to vector database via RAG Upload tab

### Issue: Too Many Iterations

**Problem:** Always hits max_iterations (5) without reaching threshold

**Solutions:**
1. Lower `confidence_threshold` from 0.80 to 0.70
2. Increase `max_iterations` to 7 if deeper search needed
3. Check document quality in database (may need higher-quality sources)

### Issue: No Opposing Evidence

**Problem:** Only supporting evidence retrieved

**Solutions:**
1. Ensure `use_contrastive=True` in full pipeline
2. Check if opposing viewpoints exist in database
3. Manually run contrastive search to test
4. Add diverse sources to database (not just confirmatory)

### Issue: Chunks Breaking Citations

**Problem:** Citations split across chunks

**Solutions:**
1. Ensure `preserve_citations=True` in chunking
2. Increase citation chunk size range: `'citation': (300, 500)`
3. Check citation detection patterns in `_detect_citations()`

---

## 📊 Performance Tips

### Faster Retrieval:
```python
# Option 1: Lower confidence threshold
self.confidence_threshold = 0.70  # Was 0.80

# Option 2: Reduce max iterations
self.max_iterations = 3  # Was 5

# Option 3: Disable contrastive search
results = agentic_rag.retrieve_with_full_pipeline(
    query=query,
    use_contrastive=False,  # Skip opposing evidence search
    use_react=True
)
```

### Higher Quality (Slower):
```python
# Option 1: Increase confidence threshold
self.confidence_threshold = 0.85  # Was 0.80

# Option 2: More iterations
self.max_iterations = 7  # Was 5

# Option 3: Enable all features
results = agentic_rag.retrieve_with_full_pipeline(
    query=query,
    use_contrastive=True,  # Get opposing evidence
    use_react=True  # Iterative refinement
)
```

---

## 🎨 Customization Examples

### Example 1: Fast Research Mode
```python
# Quick research with lower quality bar
agentic_rag.confidence_threshold = 0.65
agentic_rag.max_iterations = 3
agentic_rag.min_documents = 2

results = agentic_rag.retrieve_with_full_pipeline(
    query=query,
    use_contrastive=False,  # Skip for speed
    use_react=True
)
```

### Example 2: Deep Research Mode
```python
# Comprehensive research with high quality bar
agentic_rag.confidence_threshold = 0.90
agentic_rag.max_iterations = 7
agentic_rag.min_documents = 5

results = agentic_rag.retrieve_with_full_pipeline(
    query=query,
    use_contrastive=True,  # Get all perspectives
    use_react=True
)
```

### Example 3: Citation-Focused Mode
```python
# Prioritize cited, high-quality sources
results = agentic_rag._multi_stage_retrieval(
    query=query,
    stage=RetrievalStage.FOCUSED,  # Focused = citation-preferred
    top_k=10
)

# Filter to only cited chunks
cited_docs = [r for r in results if r.metadata.get('has_citation')]
```

---

## 📚 Code Locations

### Main Implementation:
- **Agentic RAG Service:** `src/services/agentic_rag_service.py`
- **Integration:** `src/agents/base_agent.py` (lines 254-280)
- **Reporting:** `src/services/report_generator.py` (lines 312-368)

### Key Classes:
- **AgenticRAGService:** Main service class
- **SemanticChunker:** Content-aware chunking
- **ReActState:** Iterative retrieval state
- **RetrievalResult:** Enhanced result with confidence scores

### Key Methods:
- `retrieve_with_full_pipeline()`: Complete Agentic RAG
- `retrieve_with_react()`: ReAct iterative loop
- `_contrastive_retrieval()`: Supporting + opposing evidence
- `_multi_stage_retrieval()`: 3-stage pipeline
- `_calculate_confidence()`: 4-factor confidence scoring

---

## ✅ Checklist: Is Agentic RAG Working?

### In Terminal Logs:
- [ ] See "🤖 Using Agentic RAG with ReAct iterative retrieval..."
- [ ] See "📊 Agentic RAG Results:" with confidence score
- [ ] See "Evidence Breakdown" with supporting/opposing counts
- [ ] See ReAct reasoning chain (Thought → Action → Observation)
- [ ] See confidence increasing across iterations

### In Generated Report:
- [ ] See "🤖 Agentic RAG Intelligence" section
- [ ] See confidence score (0-100%)
- [ ] See evidence composition breakdown
- [ ] See ReAct reasoning chain
- [ ] See quality assessments (✅ High-quality evidence, etc.)

### In System Behavior:
- [ ] Research takes longer than before (2-3x) due to iterations
- [ ] More documents retrieved (10-20 vs 5)
- [ ] Higher quality sources (cited, factual)
- [ ] Balanced perspectives (supporting + opposing)

---

## 🎉 Success Indicators

✅ **Working Perfectly:** Confidence 80-95%, 10-20 docs, 2-4 iterations, balanced evidence
⚠️ **Working But Tuning Needed:** Confidence 50-70%, always hits max iterations
❌ **Not Working:** No Agentic RAG logs, same behavior as before

---

## 📞 Support

- **Technical Documentation:** `AGENTIC_RAG_DOCUMENTATION.md`
- **Implementation Summary:** `AGENTIC_RAG_IMPLEMENTATION.md`
- **Code Reference:** `src/services/agentic_rag_service.py`

---

**Remember:** Agentic RAG is designed for **quality over speed**. It takes longer but delivers higher-confidence, multi-perspective, citation-rich evidence for deep financial research! 🚀
