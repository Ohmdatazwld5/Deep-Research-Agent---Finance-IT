# 🎨 Streamlit UI Visual Guide

## UI Screenshots & Layout

### 📱 Full Application Layout

```
┌─────────────────────────────────────────────────────────────────────┐
│  📊 Financial Deep Research Agent                                    │
│  Powered by LangGraph + Grok 4.1 + Multi-Source Intelligence        │
├─────────────────────────────────────────────────────────────────────┤
│                                                                       │
│  ┌──────────────────┐  ┌───────────────────────────────────────┐   │
│  │   📋 SIDEBAR     │  │  🔍 New Research | 📄 Reports |        │   │
│  │                  │  │  📊 Analytics | 🔧 Settings             │   │
│  │  ⚙️ Configuration│  ├───────────────────────────────────────┤   │
│  │                  │  │                                         │   │
│  │  Research Depth  │  │  [Tab Content Area]                    │   │
│  │  ├─ Quick        │  │                                         │   │
│  │  ├─ Standard     │  │  Enter queries, view reports,          │   │
│  │  ├─ Deep ✓       │  │  see analytics, configure settings     │   │
│  │  └─ Comprehensive│  │                                         │   │
│  │                  │  │                                         │   │
│  │  🎯 Sector Focus │  │                                         │   │
│  │  ☑ IT            │  │                                         │   │
│  │  ☑ Pharma        │  │                                         │   │
│  │                  │  │                                         │   │
│  │  📊 System Status│  │                                         │   │
│  │  Total: 5 queries│  │                                         │   │
│  │  Sectors: 2      │  │                                         │   │
│  │                  │  │                                         │   │
│  │  ✅ Grok API OK  │  │                                         │   │
│  │  ✅ Tavily OK    │  │                                         │   │
│  └──────────────────┘  └───────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────────┘
```

---

## 🔍 Tab 1: New Research

```
┌──────────────────────────────────────────────────────────────┐
│  🔍 Start New Research                                        │
├──────────────────────────────────────────────────────────────┤
│                                                               │
│  💡 Example Queries                                  [Expand] │
│                                                               │
│  ┌──────────────────────────────────────────────────────┐   │
│  │ Enter your research query:                           │   │
│  │                                                       │   │
│  │ Analyze Infosys financial performance and compare    │   │
│  │ with TCS                                              │   │
│  │                                                       │   │
│  └──────────────────────────────────────────────────────┘   │
│                                                               │
│  [🚀 Start Research]  [🗑️ Clear]                            │
│                                                               │
│  ┌──────────────────────────────────────────────────────┐   │
│  │ 🔄 Research in Progress...                           │   │
│  │                                                       │   │
│  │ ████████████░░░░░░░░  60%                            │   │
│  │                                                       │   │
│  │ 🌐 Gathering data from multiple sources...           │   │
│  └──────────────────────────────────────────────────────┘   │
└──────────────────────────────────────────────────────────────┘
```

### When Research Completes:

```
┌──────────────────────────────────────────────────────────────┐
│  ✅ Research Completed Successfully!                          │
│                                                               │
│  - Duration: 45.3 seconds                                     │
│  - Report saved: outputs/research_20260115_143022.md         │
│  - Research depth: deep                                       │
│                                                               │
│  Switch to the Report Viewer tab to see results.             │
└──────────────────────────────────────────────────────────────┘
```

---

## 📄 Tab 2: Report Viewer

```
┌──────────────────────────────────────────────────────────────┐
│  📄 Research Report Viewer                                    │
├──────────────────────────────────────────────────────────────┤
│                                                               │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐    │
│  │ 📅 Date  │  │ ⏱️ Duration│  │ 🎯 Depth │  │ 📝 Words │    │
│  │ 2026-01-15│  │   45.3s   │  │   Deep   │  │  2,450   │    │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘    │
│                                                               │
├──────────────────────────────────────────────────────────────┤
│  ### 🔍 Research Query                                        │
│  ┌──────────────────────────────────────────────────────┐   │
│  │ Analyze Infosys financial performance and compare    │   │
│  │ with TCS                                              │   │
│  └──────────────────────────────────────────────────────┘   │
│                                                               │
├──────────────────────────────────────────────────────────────┤
│  ### 📊 Full Report                                           │
│                                                               │
│  [📥 Download Report (Markdown)]                             │
│                                                               │
│  # Financial Analysis: Infosys vs TCS                        │
│                                                               │
│  ## Executive Summary                                         │
│  Infosys Limited (INFY.NS) demonstrates strong financial...  │
│                                                               │
│  ## Key Findings                                              │
│  - Revenue Growth: 12.5% YoY                                 │
│  - Profit Margin: 21.3%                                      │
│  - ROE: 28.4%                                                │
│  ...                                                          │
└──────────────────────────────────────────────────────────────┘
```

---

## 📊 Tab 3: Analytics

```
┌──────────────────────────────────────────────────────────────┐
│  📊 Research Analytics                                        │
├──────────────────────────────────────────────────────────────┤
│                                                               │
│  ┌─────────┐  ┌─────────┐  ┌─────────┐  ┌─────────┐        │
│  │ Total   │  │   Avg   │  │  Total  │  │   Avg   │        │
│  │Researches│  │ Duration│  │  Words  │  │  Words  │        │
│  │    12   │  │  38.2s  │  │ 28,450  │  │  2,371  │        │
│  └─────────┘  └─────────┘  └─────────┘  └─────────┘        │
│                                                               │
├──────────────────────────────────────────────────────────────┤
│  ⏱️ Research Duration Over Time     🎯 Depth Distribution    │
│  ┌─────────────────────────┐        ┌──────────────────┐    │
│  │         •               │        │      🟣 Quick    │    │
│  │     •       •           │        │   ┌────────┐    │    │
│  │ •               •       │        │   │   15%  │    │    │
│  │                     •   │        │   └────────┘    │    │
│  │ •                       │        │   🔵 Standard   │    │
│  └─────────────────────────┘        │   ┌────────┐    │    │
│    Jan 10  Jan 12  Jan 15           │   │   25%  │    │    │
│                                      │   └────────┘    │    │
│                                      │   🟢 Deep       │    │
│                                      │   ┌────────┐    │    │
│                                      │   │   50%  │    │    │
│                                      │   └────────┘    │    │
│                                      │   🟡 Comprehensive   │
│                                      │   ┌────────┐    │    │
│                                      │   │   10%  │    │    │
│                                      │   └────────┘    │    │
│                                      └──────────────────┘    │
├──────────────────────────────────────────────────────────────┤
│  📋 Recent Research Queries                                   │
│  ┌──────────────────────────────────────────────────────┐   │
│  │ Query              │ Duration │ Depth │ Words │ Date  │   │
│  ├────────────────────┼──────────┼───────┼───────┼───────│   │
│  │ Analyze Infosys... │  45.3s   │ Deep  │ 2,450 │ 01/15 │   │
│  │ IT sector trends...│  38.7s   │ Deep  │ 2,120 │ 01/14 │   │
│  │ Compare TCS...     │  52.1s   │Compre │ 3,200 │ 01/13 │   │
│  └────────────────────┴──────────┴───────┴───────┴───────┘   │
└──────────────────────────────────────────────────────────────┘
```

---

## 🔧 Tab 4: Settings

```
┌──────────────────────────────────────────────────────────────┐
│  🔧 System Settings & Configuration                           │
├──────────────────────────────────────────────────────────────┤
│                                                               │
│  ### 🔌 API Connections                                       │
│                                                               │
│  ┌─────────────────────┐    ┌─────────────────────┐         │
│  │ xAI / Grok API      │    │ Search APIs         │         │
│  │                     │    │                     │         │
│  │ ✅ Connected        │    │ ✅ Tavily connected │         │
│  │                     │    │                     │         │
│  │ Model: grok-beta    │    │ Providers:          │         │
│  │ Endpoint:           │    │ Tavily, DuckDuckGo  │         │
│  │ api.x.ai/v1         │    │                     │         │
│  └─────────────────────┘    └─────────────────────┘         │
│                                                               │
├──────────────────────────────────────────────────────────────┤
│  ### ⚙️ Research Configuration                                │
│                                                               │
│  ┌────────────────────────┐    ┌────────────────────────┐   │
│  │ Current Settings       │    │ Supported Sectors      │   │
│  │                        │    │                        │   │
│  │ {                      │    │ ✅ IT Sector Agent     │   │
│  │   "depth": "deep",     │    │ ✅ Pharma Sector Agent │   │
│  │   "min_steps": 5,      │    │                        │   │
│  │   "max_steps": 20,     │    │ 💡 More coming soon:   │   │
│  │   "sources": 10,       │    │ Banking, Auto, FMCG    │   │
│  │   "enable_rag": true   │    │                        │   │
│  │ }                      │    │                        │   │
│  └────────────────────────┘    └────────────────────────┘   │
│                                                               │
├──────────────────────────────────────────────────────────────┤
│  ### 💾 Database Status                                       │
│                                                               │
│  ✅ Database: data/financial_research.db                      │
│  ℹ️  Size: 245.67 KB                                          │
│                                                               │
│  ✅ Vector DB: data/chroma/                                   │
│                                                               │
├──────────────────────────────────────────────────────────────┤
│  ### 🛠️ System Actions                                        │
│                                                               │
│  [🔄 Reload Config]  [🗑️ Clear History]  [📋 View Logs]     │
└──────────────────────────────────────────────────────────────┘
```

---

## 🎨 Color Scheme & Design

### Primary Colors
- **Main Gradient**: `#667eea` (Purple) → `#764ba2` (Deep Purple)
- **Background**: `#ffffff` (White)
- **Secondary**: `#f0f2f6` (Light Gray)
- **Text**: `#262730` (Dark Gray)

### UI Elements

**Metric Cards:**
```
┌─────────────────────────────┐
│ ╔═══════════════════════╗   │
│ ║   Total Researches    ║   │ ← Gradient background
│ ║        12             ║   │   (#667eea → #764ba2)
│ ╚═══════════════════════╝   │
└─────────────────────────────┘
```

**Progress Bar:**
```
████████████████░░░░░░░░░░ 60%  ← Purple gradient
```

**Success Messages:**
```
┌────────────────────────────────┐
│ ✅ Research Completed!         │ ← Green border-left
│ Duration: 45.3 seconds         │   Light green background
└────────────────────────────────┘
```

**Warning Messages:**
```
┌────────────────────────────────┐
│ ⚠️ Using Fallback Search       │ ← Yellow border-left
│ Consider adding Tavily API     │   Light yellow background
└────────────────────────────────┘
```

---

## 📐 Layout Specifications

### Screen Breakpoints
- **Desktop**: 1920x1080 (optimal)
- **Laptop**: 1366x768 (good)
- **Tablet**: 768x1024 (supported)
- **Mobile**: 375x667 (limited)

### Component Spacing
- **Header**: 3rem font size
- **Card Padding**: 1.5rem
- **Border Radius**: 10px
- **Box Shadow**: `0 4px 6px rgba(0,0,0,0.1)`

---

## 🖱️ Interactive Elements

### Buttons
```
┌──────────────────┐
│ 🚀 Start Research│ ← Primary button (purple)
└──────────────────┘

┌──────────────────┐
│ 🗑️ Clear         │ ← Secondary button (gray)
└──────────────────┘
```

### Dropdowns
```
Research Depth:  [Deep            ▼]
                 ├─ Quick
                 ├─ Standard
                 ├─ Deep        ✓
                 └─ Comprehensive
```

### Multi-Select
```
Sector Filter:  [IT, Pharma      ▼]
                ☑ IT
                ☑ Pharma
                ☐ Banking
                ☐ Auto
```

---

## 💡 User Experience Flow

### First-Time User Journey
```
1. Land on App
   ↓
2. See Professional UI with Gradient Header
   ↓
3. Notice Sidebar with Configuration
   ↓
4. Click "New Research" Tab (default)
   ↓
5. See Example Queries (click to expand)
   ↓
6. Enter Query in Text Area
   ↓
7. Click "🚀 Start Research"
   ↓
8. Watch Real-time Progress Bar
   ↓
9. See Success Message
   ↓
10. Auto-switch to Report Viewer
    ↓
11. Read Formatted Report
    ↓
12. Download as Markdown
    ↓
13. Check Analytics Tab
    ↓
14. See Charts and Metrics
```

### Power User Flow
```
Open App → Settings Tab → Verify APIs → New Research →
Quick Query → Adjust Depth → Run → View Report →
Analytics → Download → Next Query
```

---

## 🎯 Key Visual Features

### ✨ Real-time Updates
- Progress bar animates smoothly 0-100%
- Status text changes: "Analyzing..." → "Gathering..." → "Analyzing results..."
- Duration counter updates live

### 📊 Interactive Charts
- **Hover effects**: Show exact values
- **Zoom**: Click and drag on line charts
- **Legend toggle**: Click legend to hide/show series
- **Download**: Export chart as PNG

### 🎨 Visual Feedback
- **Buttons**: Hover changes opacity
- **Cards**: Subtle shadow on hover
- **Links**: Underline on hover
- **Inputs**: Border highlight on focus

---

## 🖼️ ASCII Mock-up: Full Screen

```
╔═══════════════════════════════════════════════════════════════════════╗
║                                                                       ║
║   📊 Financial Deep Research Agent                                    ║
║   Powered by LangGraph + Grok 4.1 + Multi-Source Intelligence        ║
║                                                                       ║
╠═══════════════════════════════════════════════════════════════════════╣
║                                                                       ║
║  ╔════════════╗  ╔═══════════════════════════════════════════════╗  ║
║  ║ SIDEBAR    ║  ║ 🔍 New Research | 📄 Reports | 📊 Analytics  ║  ║
║  ║            ║  ╠═══════════════════════════════════════════════╣  ║
║  ║ Config     ║  ║                                               ║  ║
║  ║            ║  ║  Enter your research query:                   ║  ║
║  ║ Depth:     ║  ║  ┌─────────────────────────────────────────┐ ║  ║
║  ║ • Quick    ║  ║  │ Analyze Infosys financial performance  │ ║  ║
║  ║ • Standard ║  ║  │ and compare with TCS                    │ ║  ║
║  ║ ⦿ Deep     ║  ║  └─────────────────────────────────────────┘ ║  ║
║  ║ • Compre   ║  ║                                               ║  ║
║  ║            ║  ║  ┌──────────────┐  ┌──────────┐              ║  ║
║  ║ Sector:    ║  ║  │🚀 Start      │  │🗑️ Clear │              ║  ║
║  ║ ☑ IT       ║  ║  └──────────────┘  └──────────┘              ║  ║
║  ║ ☑ Pharma   ║  ║                                               ║  ║
║  ║            ║  ║  ╔═══════════════════════════════════════╗   ║  ║
║  ║ Status:    ║  ║  ║ 🔄 Research in Progress...            ║   ║  ║
║  ║ Queries: 5 ║  ║  ║                                       ║   ║  ║
║  ║ Sectors: 2 ║  ║  ║ ██████████████░░░░░░░░ 65%            ║   ║  ║
║  ║            ║  ║  ║                                       ║   ║  ║
║  ║ ✅ Grok OK ║  ║  ║ 🌐 Gathering data from sources...     ║   ║  ║
║  ║ ✅ Tavily  ║  ║  ╚═══════════════════════════════════════╝   ║  ║
║  ╚════════════╝  ╚═══════════════════════════════════════════════╝  ║
║                                                                       ║
╚═══════════════════════════════════════════════════════════════════════╝
```

---

**This visual guide gives you a complete picture of the Streamlit UI design!** 🎨
