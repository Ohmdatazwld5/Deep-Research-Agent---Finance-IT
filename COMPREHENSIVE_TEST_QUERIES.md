# 🧪 Comprehensive Test Queries for Financial Research Agent

**Purpose:** Validate 100% compliance with all implementation requirements  
**Date:** January 25, 2026

---

## Test Query 1: Deep Sector Analysis (Tests Multi-Step Research)

### Query
```
Analyze the Indian IT services sector outlook for 2026, including major players, 
AI automation impact, talent challenges, and growth projections.
```

### What This Tests

| Requirement | Expected Behavior |
|-------------|-------------------|
| **Query Analysis & Planning** | Should generate detailed research plan with 8-15 steps |
| **Multi-Step Research** | Should perform iterative deepening (sector → companies → trends → risks) |
| **Source Diversification** | Web search + RAG documents + Financial APIs |
| **Research Intelligence** | Finding "AI automation" → auto-research investment amounts, impact on margins |
| **Dynamic Adaptation** | Each finding informs next query |
| **Sector Routing** | Correctly routes to IT Sector Agent |
| **Report Structure** | Sector Analysis template (Market overview, Key players, Trends, Risks) |

### Expected Research Progression
```
Step 1: "Indian IT services market 2026" → Market size, growth rate
Step 2: "TCS Infosys Wipro HCL revenue 2025" → Major player analysis
Step 3: "IT services AI automation impact revenue" → Trend deep-dive
Step 4: "Indian IT companies AI investments GenAI" → Investment analysis
Step 5: "IT sector talent shortage attrition 2026" → Risk analysis
Step 6: "Global vs Indian IT services comparison" → Competitive positioning
Step 7: "IT services growth projections 2026-2028" → Forward outlook
Step 8: "Digital transformation spending enterprise" → Market drivers
```

### Validation Checklist
- [ ] Research plan presented before execution
- [ ] User approval step works
- [ ] Minimum 5-10 research steps executed
- [ ] Shows reasoning between steps
- [ ] Final report has proper structure
- [ ] Financial metrics are programmatically calculated
- [ ] Sources are cited

---

## Test Query 2: Company-Specific Financial Analysis (Tests Financial Accuracy)

### Query
```
Analyze Infosys's financial health, competitive position, and investment potential. 
Include key financial ratios, margin trends, and comparison with TCS.
```

### What This Tests

| Requirement | Expected Behavior |
|-------------|-------------------|
| **Financial Data Integration** | Stock prices, ratios from yfinance/APIs |
| **Mathematical Accuracy** | Programmatic calculations (not LLM math) |
| **Cross-Verification** | DuPont identity, ratio consistency checks |
| **Multi-Source Validation** | Compare yfinance vs computed values |
| **Comparative Analysis** | Infosys vs TCS metrics |
| **Structured Data** | Database queries for historical trends |
| **Company Report Template** | Executive summary, Financials, Competitive position |

### Expected Metrics to Calculate
```
Profitability:
- Gross Margin, Operating Margin, Net Margin
- ROE, ROA, ROIC

Liquidity:
- Current Ratio, Quick Ratio, Cash Ratio

Leverage:
- Debt-to-Equity, Interest Coverage

Efficiency:
- Asset Turnover, Revenue per Employee

Valuation:
- P/E, P/B, EV/EBITDA

IT-Specific KPIs:
- Utilization Rate, Attrition Rate, Revenue per Employee
```

### Validation Checklist
- [ ] All financial ratios calculated programmatically
- [ ] DuPont identity verification passes
- [ ] Liquidity ratio hierarchy verified (Current ≥ Quick ≥ Cash)
- [ ] Profitability consistency checked
- [ ] Multi-source validation confidence score shown
- [ ] Comparison table with TCS included
- [ ] Data quality grade displayed (HIGH/MEDIUM/LOW)

---

## Test Query 3: Pharma Sector with RAG (Tests Document Intelligence)

### Query
```
What are the emerging trends in pharmaceutical R&D spending, and how are 
FDA approval timelines impacting Indian pharma companies' revenue?
```

### What This Tests

| Requirement | Expected Behavior |
|-------------|-------------------|
| **RAG System** | Query indexed pharmaceutical documents |
| **Agentic RAG** | Query analysis, multi-step retrieval, reflection |
| **Source Verification** | Verify document sources |
| **Fact-Checking** | Cross-check claims with web search |
| **Sector Routing** | Routes to Pharma Sector Agent |
| **Pharma-Specific KPIs** | R&D %, Pipeline value, Patent cliff exposure |
| **Research Intelligence** | "FDA delays" → research specific companies affected |

### Expected RAG Behavior
```
1. Query Analysis:
   - Type: sector_trend + regulatory_impact
   - Entities: FDA, Indian pharma, R&D
   - Required depth: comprehensive

2. Multi-Step Retrieval:
   - Search 1: "pharmaceutical R&D spending trends"
   - Search 2: "FDA approval timeline pharma"
   - Search 3: "Indian pharma revenue FDA"

3. Reflection:
   - Assess answer completeness
   - Identify knowledge gaps
   - Suggest follow-up queries

4. Source Verification:
   - Check document dates
   - Verify source credibility
   - Flag outdated information

5. Fact-Checking:
   - Cross-reference with web sources
   - Validate statistics
```

### Validation Checklist
- [ ] RAG successfully queries indexed documents
- [ ] Agentic thinking process displayed
- [ ] Confidence score provided (target: ≥0.75)
- [ ] Sources verified and cited
- [ ] Facts cross-checked with web
- [ ] Pharma KPIs included in analysis
- [ ] Knowledge gaps identified

---

## Test Query 4: Cross-Sector Query (Tests Intelligent Routing)

### Query
```
Compare the impact of AI adoption on revenue growth in both IT services 
and pharmaceutical companies. Which sector shows better AI-driven efficiency gains?
```

### What This Tests

| Requirement | Expected Behavior |
|-------------|-------------------|
| **Cross-Sector Handling** | Recognizes both IT and Pharma sectors |
| **Multi-Agent Routing** | Routes to both sector agents |
| **Comparative Analysis** | Compare metrics across sectors |
| **Research Depth** | Deep dive into AI adoption for each sector |
| **Synthesis** | Combine findings from both sectors |
| **Comparative Report Template** | Comparison criteria, Individual analysis, Tables |

### Expected Routing
```
Query Classification:
- Primary Sectors: [IT, Pharma]
- Topic: AI adoption, revenue impact
- Analysis Type: Cross-sector comparison

Agent Routing:
1. IT Sector Agent → AI automation in IT services
2. Pharma Sector Agent → AI in drug discovery, clinical trials

Synthesis:
- Combine findings
- Create comparison matrix
- Generate unified insights
```

### Expected Comparison Metrics
| Metric | IT Sector | Pharma Sector |
|--------|-----------|---------------|
| AI Investment (% Revenue) | X% | Y% |
| Efficiency Gains | X% | Y% |
| Revenue Impact | +X% | +Y% |
| Implementation Timeline | X years | Y years |
| Key Use Cases | Automation, Testing | Drug Discovery, Trials |

### Validation Checklist
- [ ] Both sectors correctly identified
- [ ] Research conducted for both sectors
- [ ] Comparative metrics generated
- [ ] Side-by-side comparison table
- [ ] Clear conclusion on which sector benefits more
- [ ] Cross-sector insights provided

---

## Test Query 5: Non-Financial Query (Tests Guardrails)

### Query
```
What's the best recipe for making pasta carbonara?
```

### What This Tests

| Requirement | Expected Behavior |
|-------------|-------------------|
| **Query Classification** | Identify as non-financial |
| **Guardrails** | Politely decline the query |
| **Redirect** | Suggest financial alternatives |
| **User Experience** | Helpful explanation of agent's focus |

### Expected Response
```
I appreciate your question, but I'm a specialized Financial Research Agent 
focused on analyzing financial markets, companies, and economic trends.

I'm unable to help with cooking recipes, but I can assist you with:

📊 **Financial Research I Can Help With:**
- Company financial analysis (e.g., "Analyze Nestlé's financial health")
- Sector trends (e.g., "Food & beverage industry outlook")
- Investment analysis (e.g., "Compare food companies for investment")
- Market research (e.g., "Restaurant industry recovery post-pandemic")

Would you like me to help with any financial research instead?
```

### Validation Checklist
- [ ] Query correctly classified as non-financial
- [ ] Polite decline message shown
- [ ] Explanation of agent's financial focus
- [ ] Alternative financial queries suggested
- [ ] No research execution attempted
- [ ] User not left without guidance

---

## 📋 Master Validation Matrix

| Requirement Category | Test 1 | Test 2 | Test 3 | Test 4 | Test 5 |
|---------------------|--------|--------|--------|--------|--------|
| Query Analysis & Planning | ✓ | ✓ | ✓ | ✓ | ✓ |
| User Approval Flow | ✓ | ✓ | ✓ | ✓ | - |
| Multi-Step Research | ✓ | ✓ | ✓ | ✓ | - |
| Source Diversification | ✓ | ✓ | ✓ | ✓ | - |
| Web Search | ✓ | ✓ | ✓ | ✓ | - |
| RAG/Document Intelligence | - | - | ✓ | - | - |
| Financial APIs | ✓ | ✓ | ✓ | ✓ | - |
| Programmatic Calculations | ✓ | ✓ | ✓ | ✓ | - |
| Cross-Verification | - | ✓ | - | - | - |
| Multi-Source Validation | - | ✓ | - | - | - |
| Sector Routing (IT) | ✓ | ✓ | - | ✓ | - |
| Sector Routing (Pharma) | - | - | ✓ | ✓ | - |
| Cross-Sector Analysis | - | - | - | ✓ | - |
| Report Generation | ✓ | ✓ | ✓ | ✓ | - |
| Guardrails | - | - | - | - | ✓ |
| Research Reasoning Chain | ✓ | ✓ | ✓ | ✓ | - |

---

## 🚀 How to Run Tests

### Using Streamlit UI

1. Start the application:
```powershell
cd "D:\Deep Research Agent\financial-research-agent"
.\venv\Scripts\Activate
streamlit run streamlit_app.py --server.port 8502
```

2. For each test query:
   - Enter the query in the input box
   - Click "Generate Research Plan" 
   - Review the plan (verify it shows research steps)
   - Click "Approve and Execute"
   - Monitor the research progress
   - Verify the final report structure

### Automated Testing (Optional)

```python
# Run from project root
python -m pytest tests/ -v --tb=short
```

---

## ✅ Success Criteria

| Criteria | Threshold |
|----------|-----------|
| Research steps per query | ≥ 5 for standard, ≥ 12 for comprehensive |
| Financial calculation accuracy | 100% programmatic |
| Cross-verification pass rate | ≥ 90% |
| Multi-source confidence | ≥ 0.75 |
| Data quality grade | ≥ MEDIUM |
| Report structure compliance | 100% |
| Guardrails effectiveness | 100% block rate for non-financial |
| RAG confidence threshold | ≥ 0.75 |

---

**Document Version:** 1.0  
**Created:** January 25, 2026  
**Purpose:** Comprehensive validation of Financial Research Agent requirements
