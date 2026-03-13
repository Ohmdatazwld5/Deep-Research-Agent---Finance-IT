# 🧪 Agentic RAG Testing Guide - RAG Upload Tab

## 🎯 Perfect Testing Environment

The **RAG Upload** tab is now the ideal place to test all Agentic RAG features in isolation!

---

## 📋 Quick Test Steps

### Step 1: Upload a Document
1. Go to **"RAG Upload"** tab
2. Upload a financial document (PDF, TXT, or DOCX)
   - Example: Annual report, earnings transcript, financial statement
3. Watch it being processed with **semantic chunking** ✅

**What You'll See:**
```
✅ [filename].pdf indexed successfully
```

**Behind the scenes:**
- 📝 Document chunked with semantic awareness
- 🔖 Citations preserved (100%)
- 📊 Content typed (fact/concept/citation/analysis)
- 🎯 Entities extracted (companies, metrics)

---

### Step 2: Configure Agentic RAG

**Controls:**
- ✅ **Enable ReAct** (default ON) - Iterative retrieval
- ✅ **Enable Contrastive** (default ON) - Find opposing views
- 🎚️ **Confidence Threshold** (0.80 default) - Stop when this confident

**Recommended Settings:**

**Fast Test (Quick Results):**
```
✅ ReAct: ON
❌ Contrastive: OFF
🎚️ Threshold: 0.70
```

**Comprehensive Test (High Quality):**
```
✅ ReAct: ON
✅ Contrastive: ON
🎚️ Threshold: 0.85
```

**Simple Test (No Iterations):**
```
❌ ReAct: OFF
❌ Contrastive: OFF
🎚️ Threshold: N/A (won't iterate)
```

---

### Step 3: Ask a Question

**Example Queries:**

**Factual Query:**
```
What was the R&D expenditure in Q3 2024?
```
Expected: High relevance, factual chunks, quick confidence

**Analytical Query:**
```
Are operating margins improving or declining?
```
Expected: Analysis chunks, moderate confidence, may need iterations

**Contradictory Query:**
```
Is the company's financial health strong or weak?
```
Expected: **Contrastive RAG activates**, finds both positive AND negative evidence

**Comparative Query:**
```
Compare revenue growth between Q2 and Q3
```
Expected: Multiple chunks, iterative refinement

---

## 📊 What You'll See in Results

### Metrics Dashboard
```
┌─────────────┬─────────────┬─────────────┬─────────────┐
│ 📊 Confidence │ 📄 Documents │ 🔄 Iterations │ 🎯 Quality  │
│    87%       │      15      │      3       │    0.82     │
└─────────────┴─────────────┴─────────────┴─────────────┘
```

### Evidence Composition
```
┌─────────────┬─────────────┬─────────────┬─────────────┐
│ ✅ Supporting │ ⚠️ Opposing  │ ➖ Neutral   │ 🔗 Sources  │
│      9       │      4       │      2       │     11      │
└─────────────┴─────────────┴─────────────┴─────────────┘
```

### ReAct Reasoning Chain
```
🧠 ReAct Reasoning Chain

- Thought 1: I need to find relevant information about: [query]
- Action 1: broad_search
- Observation 1: Retrieved 10 documents. Total: 10
- Confidence 1: 45.00%
- Thought 2: Low confidence - need more diverse sources and perspectives.
- Action 2: focused_search
- Observation 2: Retrieved 5 documents. Total: 15
- Confidence 2: 67.00%
- Thought 3: Moderate confidence - need to validate findings and fill gaps.
- Action 3: contrastive_search
- Observation 3: Retrieved 8 documents. Total: 23
- Confidence 3: 87.00%
```

### Retrieved Documents
```
✅ Result 1 - [source]
┌─────────────┬─────────────┬─────────────┐
│ Confidence  │ Relevance   │ Quality     │
│    92%      │    95%      │    0.88     │
└─────────────┴─────────────┴─────────────┘

Evidence Type: SUPPORTING
Content: [document chunk with preserved citations]

🔍 Metadata: [JSON showing chunk type, section, citations]
```

---

## 🧪 Specific Test Cases

### Test 1: Basic Retrieval (No Iterations)
**Settings:**
- ❌ ReAct: OFF
- ❌ Contrastive: OFF

**Query:** "What was the revenue in Q3?"

**Expected:**
- ⚡ Fast (< 1 second)
- 📊 Confidence: Unknown (no scoring without ReAct)
- 📄 Documents: 5-10
- 🔄 Iterations: 1 (single pass)

---

### Test 2: ReAct Iterations
**Settings:**
- ✅ ReAct: ON
- ❌ Contrastive: OFF
- 🎚️ Threshold: 0.80

**Query:** "What are the key risks mentioned in the report?"

**Expected:**
- ⏱️ Slower (2-5 seconds)
- 📊 Confidence: 75-85%
- 📄 Documents: 10-20
- 🔄 Iterations: 2-4
- 🧠 Reasoning chain visible

---

### Test 3: Contrastive Evidence
**Settings:**
- ✅ ReAct: ON
- ✅ Contrastive: ON
- 🎚️ Threshold: 0.80

**Query:** "Is the company's financial health improving or declining?"

**Expected:**
- ⏱️ Slowest (3-7 seconds)
- 📊 Confidence: 80-90%
- 📄 Documents: 15-25
- ✅ Supporting: 8-12 docs
- ⚠️ Opposing: 3-8 docs
- ➖ Neutral: 2-5 docs
- 🔄 Iterations: 3-5
- 📊 Balanced perspective indicator

---

### Test 4: Low Confidence Scenario
**Settings:**
- ✅ ReAct: ON
- 🎚️ Threshold: 0.90 (very high)

**Query:** "What is the future product roadmap?"

**Expected:**
- 🔄 Hits max iterations (5)
- 📊 Confidence: 65-75% (below threshold)
- ⚠️ May not reach target confidence
- 📄 Many documents retrieved (20-30)
- 💡 Shows system keeps trying until max iterations

---

### Test 5: Semantic Chunking Validation
**After uploading a document with citations:**

**Query:** "What does [Author, Year] say about [topic]?"

**Expected:**
- 🔖 Citations preserved intact
- 📝 Citation chunks (200-400 chars)
- ✅ has_citation: true in metadata
- 📊 High quality score (0.80-1.0)

---

## 📊 Success Indicators

### ✅ Working Perfectly:
- [ ] Confidence scores visible (0-100%)
- [ ] Evidence breakdown shown
- [ ] ReAct reasoning chain appears (when enabled)
- [ ] Supporting + Opposing evidence (when contrastive enabled)
- [ ] Iterations increase confidence
- [ ] Quality scores > 0.70
- [ ] Citations preserved in chunks

### ⚠️ Needs Tuning:
- [ ] Always hits max iterations
- [ ] Confidence stuck at 40-50%
- [ ] No opposing evidence found (contrastive mode)
- [ ] Citations breaking across chunks

### ❌ Not Working:
- [ ] No confidence scores shown
- [ ] No reasoning chain (when ReAct enabled)
- [ ] Same as basic RAG (no improvements)
- [ ] Errors during retrieval

---

## 🎯 Quick Validation Checklist

After testing, verify:

### Semantic Chunking ✅
- [ ] Documents chunked intelligently
- [ ] Different chunk types detected (fact/concept/citation/analysis)
- [ ] Variable chunk sizes (not all 500 chars)
- [ ] Citations preserved (100%)
- [ ] Entities extracted (companies, metrics)

### ReAct Loop ✅
- [ ] Iterations visible (1-5)
- [ ] Confidence increases across iterations
- [ ] Reasoning chain shown (Thought → Action → Observation)
- [ ] Stops when threshold met
- [ ] Different retrieval strategies per iteration

### Contrastive Search ✅
- [ ] Supporting evidence found
- [ ] Opposing evidence found (when contradictory topic)
- [ ] Evidence types labeled correctly
- [ ] Balanced perspective achieved

### Confidence Scoring ✅
- [ ] Overall confidence calculated (0-100%)
- [ ] Per-document confidence shown
- [ ] Quality scores visible (0-1.0)
- [ ] Relevance scores shown (0-100%)
- [ ] Stops when threshold reached

### Quality Assessment ✅
- [ ] 3 dimensions scored (relevance, recency, quality)
- [ ] High-quality chunks preferred
- [ ] Cited content scored higher
- [ ] Factual chunks prioritized for validation

---

## 💡 Pro Tips

### Tip 1: Test with Different Document Types
- **Annual Report PDF:** Complex structure, many sections → Tests section detection
- **Plain Text Transcript:** Simple format → Tests basic chunking
- **Financial Statement:** Tables, numbers → Tests entity extraction

### Tip 2: Monitor Terminal Logs
While testing RAG queries, check terminal for detailed logs:
```
🤖 Using Agentic RAG with ReAct iterative retrieval...
📊 Agentic RAG Results: 15 docs, 87% confidence, 3 iterations
```

### Tip 3: Compare Settings
Run same query with different settings:
1. No ReAct, No Contrastive → Baseline
2. ReAct only → See iterations
3. ReAct + Contrastive → See full power

### Tip 4: Test Edge Cases
- **Empty database:** Upload no docs, query anyway → Should handle gracefully
- **Unrelated query:** Query about topic not in docs → Low confidence, few results
- **Very specific query:** Exact phrase from document → High confidence, precise results

---

## 🚀 Sample Test Session

### 1. Upload Document
```
📁 Upload: "Sun_Pharma_Annual_Report_2024.pdf"
✅ Indexed successfully with 147 semantic chunks
```

### 2. Query 1 - Factual (Fast Mode)
```
Settings: No ReAct, No Contrastive
Query: "What was the revenue in FY 2024?"

Results:
📊 Confidence: N/A (single-pass)
📄 Documents: 5
⏱️ Time: 0.3s

✅ Result 1: "Total revenue: $4.2B, up 12% YoY"
```

### 3. Query 2 - Analytical (ReAct Mode)
```
Settings: ReAct ON, Contrastive OFF, Threshold 0.80
Query: "What are the key growth drivers?"

Results:
📊 Confidence: 83%
📄 Documents: 12
🔄 Iterations: 3
⏱️ Time: 2.1s

🧠 Reasoning:
- Thought 1: Need broad overview of growth drivers
- Action 1: broad_search → 45% confidence
- Thought 2: Need more specific data on growth factors
- Action 2: focused_search → 68% confidence
- Thought 3: Validate with factual chunks
- Action 3: validation_search → 83% confidence ✅
```

### 4. Query 3 - Contradictory (Full Mode)
```
Settings: ReAct ON, Contrastive ON, Threshold 0.85
Query: "Are pipeline prospects strong or weak?"

Results:
📊 Confidence: 88%
📄 Documents: 18
🔄 Iterations: 4
⏱️ Time: 3.5s

Evidence Breakdown:
✅ Supporting: 10 ("Strong pipeline with 15 drugs in Phase III")
⚠️ Opposing: 5 ("Patent cliff concerns for key drugs")
➖ Neutral: 3 (Background info)

📊 Balanced perspective achieved!
```

---

## 🎉 Ready to Test!

**Your RAG Upload tab is now a full Agentic RAG testing environment!**

1. **Upload** a financial document
2. **Configure** ReAct/Contrastive settings
3. **Query** and watch the magic happen
4. **Analyze** results with full transparency

**No need to run full research queries** - test Agentic RAG features directly! 🚀
