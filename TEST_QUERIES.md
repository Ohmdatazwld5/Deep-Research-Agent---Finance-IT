# 🧪 Test Queries for Financial Research Agent

**Date:** January 22, 2026  
**Purpose:** Test all 3 new features (inline citations, gap detection, sector intelligence)

---

## 📋 Test Query 1: Pharma Sector Intelligence

### Query:
```
Analyze Sun Pharma's drug pipeline and patent cliff risks for 2026-2027
```

### What This Tests:
- ✅ **Feature #3:** FDA Approval Tracker (extract pipeline drugs)
- ✅ **Feature #3:** Patent Cliff Analyzer (identify expiring patents)
- ✅ **Feature #1:** Inline citations in intelligence sections
- ✅ Pharma sector-specific agent routing
- ✅ Multi-source synthesis (web + financial data)

### Expected Output:
- 🏥 **FDA Pipeline Intelligence** section showing:
  - Drugs in Phase 1/2/3 trials
  - Recent FDA approvals
  - PDUFA dates
- ⚠️ **Patent Cliff Analysis** section showing:
  - Patents expiring 2026-2027
  - Estimated revenue impact
  - Generic competition risks
- **[1], [2], [3]** citations throughout
- Research reasoning chain
- Quality metrics

### Research Depth:
`Deep` (8-12 steps for comprehensive pipeline analysis)

---

## 📋 Test Query 2: IT Sector Intelligence

### Query:
```
Research TCS digital transformation revenue trends and major deal wins in Q3 2024
```

### What This Tests:
- ✅ **Feature #3:** Deal Wins Tracker (extract large contracts)
- ✅ **Feature #3:** Digital Revenue Tracker (track digital revenue %)
- ✅ **Feature #1:** Inline citations for every claim
- ✅ IT sector-specific agent routing
- ✅ Financial data integration (yfinance)
- ✅ Time-specific research (Q3 2024)

### Expected Output:
- 💼 **Major Deal Wins** section showing:
  - Large contract wins (>$100M TCV)
  - Client acquisition announcements
  - Partnership deals
- 💻 **Digital Revenue Trends** section showing:
  - Digital revenue as % of total
  - Quarter-over-quarter growth
  - Cloud/AI business metrics
- **[1], [2], [3]** citations with source URLs
- Company financial analysis
- Competitive positioning vs Infosys/Wipro

### Research Depth:
`Deep` (8-12 steps for comprehensive analysis)

---

## 📋 Test Query 3: Research Gap Detection

### Query:
```
Quick overview of Indian IT sector trends
```

### What This Tests:
- ✅ **Feature #2:** Research Gap Detection (should detect many gaps)
- ✅ **Feature #1:** Inline citations even in quick mode
- ✅ Sector routing (IT)
- ✅ Quick research mode (fewer steps = more gaps)
- ✅ Research reasoning transparency

### Expected Output:
- ⚠️ **Research Gaps Detected** section showing:
  - "Limited information on competitive positioning"
  - "No recent/current year data found" (if quick search misses it)
  - "Limited source diversity (only 2-3 unique sources)"
- **Recommendation:** "Consider 3-5 additional targeted searches"
- Research reasoning showing quick approach
- Lower quality scores (depth < 100%)
- **[1], [2], [3]** citations for available data

### Research Depth:
`Quick` (3-5 steps - intentionally limited to trigger gap detection)

---

## 🎯 How to Test

### Step 1: Start Streamlit
```powershell
streamlit run streamlit_app.py
```

### Step 2: Test Query 1 (Pharma Intelligence)
1. Navigate to **Tab 1: Research**
2. Paste Query 1
3. Select Research Depth: **Deep**
4. Click **Generate Research Plan**
5. Review plan, click **Approve & Execute**
6. Wait ~90-120 seconds
7. Verify:
   - ✅ FDA Pipeline Intelligence section appears
   - ✅ Patent Cliff Analysis section appears
   - ✅ Inline citations [1], [2], [3] present
   - ✅ Sources section lists all with IDs

### Step 3: Test Query 2 (IT Intelligence)
1. Navigate to **Tab 1: Research**
2. Paste Query 2
3. Select Research Depth: **Deep**
4. Click **Generate Research Plan**
5. Approve & Execute
6. Wait ~90-120 seconds
7. Verify:
   - ✅ Major Deal Wins section appears
   - ✅ Digital Revenue Trends section appears
   - ✅ Citations reference specific sources
   - ✅ TCS financial metrics included

### Step 4: Test Query 3 (Gap Detection)
1. Navigate to **Tab 1: Research**
2. Paste Query 3
3. Select Research Depth: **Quick**
4. Click **Generate Research Plan**
5. Approve & Execute
6. Wait ~30-45 seconds (faster due to quick mode)
7. Verify:
   - ✅ Research Gaps Detected section appears
   - ✅ Multiple gaps listed
   - ✅ Recommendation for additional searches
   - ✅ Quality score < 100%

---

## 📊 Success Criteria

| Feature | Test Query | Must Have | Nice to Have |
|---------|-----------|-----------|--------------|
| **Inline Citations** | All 3 | [1], [2], [3] in text, Sources section with IDs | 15+ unique sources |
| **Gap Detection** | Query 3 | ⚠️ section, 3+ gaps listed | Actionable recommendations |
| **FDA Tracker** | Query 1 | 🏥 section, pipeline drugs | Phase breakdown, PDUFA dates |
| **Patent Cliff** | Query 1 | ⚠️ section, expiring patents | Revenue impact estimates |
| **Deal Wins** | Query 2 | 💼 section, contract mentions | TCV values, client names |
| **Digital Revenue** | Query 2 | 💻 section, revenue % | QoQ growth trends |

---

## 🐛 Troubleshooting

### Issue: "No sector intelligence sections appear"
**Cause:** sector_intelligence.py file not created yet  
**Fix:** Need to create the `src/services/sector_intelligence.py` module

### Issue: "AttributeError: 'ResearchState' object has no attribute 'sources'"
**Cause:** State not initialized with new fields  
**Fix:** Restart research from scratch (state initialization will include new fields)

### Issue: "Research gaps section doesn't appear"
**Cause:** Using Deep/Comprehensive mode (fewer gaps detected)  
**Fix:** Use Quick or Standard mode to trigger gap detection

### Issue: "Inline citations show [0] or missing"
**Cause:** Source counter not incrementing  
**Fix:** Verify `state` parameter passed to `search_web()` in base_agent.py

---

## 📝 Alternative Test Queries

### Pharma Variations:
- "Compare biosimilar portfolios of Biocon vs Dr. Reddy's"
- "Analyze Cipla's vaccine development pipeline and FDA approval timeline"
- "Research patent expiry risks for Indian pharma companies in 2026"

### IT Variations:
- "Compare digital revenue growth: Infosys vs Wipro vs TCS"
- "Analyze HCL Tech's AI/ML service offerings and deal momentum"
- "Research cloud migration deal wins in Indian IT sector"

### Gap Detection Variations:
- "Quick analysis of pharma sector M&A activity" (Quick mode)
- "Brief overview of IT sector attrition trends" (Standard mode)
- Any query with "quick" or "brief" (triggers lighter research)

---

**READY TO TEST! 🚀**

Start with Query 1 to see all features in action.
