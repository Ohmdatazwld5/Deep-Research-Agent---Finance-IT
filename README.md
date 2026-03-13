# Financial Deep Research Agent 🚀

> **AI-Powered Financial Research System using Grok AI & LangGraph**

A production-ready, modular financial research agent that conducts deep, comprehensive research similar to Claude's Deep Research mode, specialized for the financial domain with sector-specific expertise.

## ✅ Core Research Capabilities

**This system is specifically designed to satisfy enterprise-grade deep research requirements:**

1. **✅ Execute Extensive Research Loops** (10-30 steps)
   - Iterative research process with intelligent follow-up queries
   - Minimum guaranteed research depth enforcement
   - Multi-phase research: exploration → deepening → extension

2. **✅ Synthesize from Diverse Financial Sources**
   - Web search (Tavily, SerpAPI, DuckDuckGo)
   - Financial APIs (yfinance, Alpha Vantage)
   - RAG system with vector database
   - Programmatic calculations (30+ metrics)

3. **✅ Provide In-Depth Analysis** (not surface-level)
   - Sector-specific domain expertise
   - Programmatic financial calculations (no LLM hallucination)
   - Multi-layer analysis: data → calculation → synthesis → insights
   - Comparative and trend analysis

4. **✅ Present Research Plans Before Execution** (transparency)
   - Detailed research strategy displayed upfront
   - Configuration visibility (steps, sources, depth)
   - User approval workflow (CLI auto-approve, UI manual)

**See [REQUIREMENTS_VERIFICATION.md](REQUIREMENTS_VERIFICATION.md) for detailed verification.**

## 🌟 Key Features

- **Deep Research Capabilities**: 10-30 iterative research steps with intelligent query generation
- **Sector Specialization**: IT and Pharma sector agents with domain expertise
- **Multi-Source Data Integration**: Web search, financial APIs, and RAG system
- **Programmatic Analysis**: Accurate financial calculations (30+ metrics) separate from LLM reasoning
- **Comprehensive Reports**: Structured markdown reports with source attribution
- **LangGraph Workflow**: State-managed research pipeline for reliability
- **Streamlit UI**: Beautiful web interface for visual research and analytics
- **Production-Ready**: Clean, modular architecture with error handling and logging

## 📋 Table of Contents

- [Architecture](#architecture)
- [Installation](#installation)
- [Configuration](#configuration)
- [Usage](#usage)
  - [CLI Mode](#cli-mode)
  - [Streamlit UI](#streamlit-ui) ⭐ **NEW!**
- [Features Deep Dive](#features-deep-dive)
- [Project Structure](#project-structure)
- [Development](#development)
- [Examples](#examples)

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Orchestrator Agent                        │
│          (Query Classification & Routing)                    │
└──────────────┬──────────────────────┬───────────────────────┘
               │                      │
       ┌───────▼──────┐      ┌───────▼──────────┐
       │ IT Sector    │      │ Pharma Sector    │
       │ Agent        │      │ Agent            │
       └───────┬──────┘      └───────┬──────────┘
               │                     │
               └──────────┬──────────┘
                          │
          ┌───────────────▼────────────────┐
          │   LangGraph Workflow Engine    │
          │   (State Management)           │
          └───────────────┬────────────────┘
                          │
      ┌───────────────────┼────────────────────┐
      │                   │                    │
┌─────▼─────┐   ┌────────▼────────┐   ┌──────▼─────┐
│ Grok AI   │   │ Data Sources    │   │ Analysis   │
│ (xAI)     │   │ - Web Search    │   │ Engine     │
│           │   │ - Financial APIs│   │            │
│           │   │ - RAG/VectorDB  │   │            │
└───────────┘   └─────────────────┘   └────────────┘
```

## 🚀 Installation

### Prerequisites

- Python 3.9 or higher
- pip package manager
- Git

### Step-by-Step Setup

1. **Clone the repository**
   ```powershell
   git clone <repository-url>
   cd financial-research-agent
   ```

2. **Create virtual environment**
   ```powershell
   python -m venv venv
   venv\Scripts\activate
   ```

3. **Install dependencies**
   ```powershell
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```powershell
   copy .env.example .env
   ```
   
   Edit `.env` file and add your API keys:
   ```env
   XAI_API_KEY=your_xai_api_key_here
   TAVILY_API_KEY=your_tavily_api_key_here  # Optional but recommended
   ```

5. **Verify installation**
   ```powershell
   python src/main.py --validate
   ```

## ⚙️ Configuration

### Required API Keys

1. **xAI API Key** (Required)
   - Get from: https://console.x.ai/
   - Used for: Grok AI LLM capabilities

2. **Tavily API Key** (Recommended)
   - Get from: https://tavily.com/
   - Used for: Advanced web search
   - Fallback: DuckDuckGo (free, no key needed)

### Optional API Keys

- **Alpha Vantage**: Free stock data API
- **Financial Modeling Prep**: Comprehensive financial data
- **SerpAPI**: Alternative search provider

### Configuration Files

- **`.env`**: API keys and secrets
- **`src/config/settings.py`**: System configuration
  - Research depth presets
  - Sector keywords
  - Financial metrics definitions
  - Output formats

## 📖 Usage

You can use the Financial Deep Research Agent in two ways:

### 🖥️ CLI Mode

#### Interactive Mode (Default)

```powershell
python src/main.py
```

Interactive mode allows continuous queries:
```
🔍 Enter your research query: Analyze the IT services sector in India
📊 Research depth (quick/standard/deep/comprehensive) [deep]: deep
```

#### Single Query Mode

```powershell
python src/main.py --query "Analyze Infosys financial performance" --depth deep
```

#### Demo Mode

Run pre-configured demo queries:
```powershell
python src/main.py --demo
```

#### Command Line Arguments

```powershell
python src/main.py --help

Options:
  --query, -q TEXT           Research query to execute
  --depth, -d [quick|standard|deep|comprehensive]
                            Research depth level (default: deep)
  --output, -o TEXT         Output file path for report
  --demo                    Run demonstration with sample queries
  --validate                Validate environment configuration only
  --verbose, -v             Enable verbose logging
```

### 🌐 Streamlit UI ⭐ **NEW!**

**Beautiful web interface for interactive research!**

#### Quick Start

```powershell
# Install UI dependencies (if not already installed)
pip install streamlit plotly altair

# Launch the web UI
streamlit run streamlit_app.py
```

Then open your browser to: **http://localhost:8501**

#### UI Features

- **🔍 New Research Tab**: Enter queries with real-time progress tracking
- **📄 Report Viewer Tab**: View and download generated reports
- **📊 Analytics Tab**: Charts, metrics, and research history
- **🔧 Settings Tab**: API status, configuration, and system actions

#### Perfect For:
- ✅ Demos and presentations
- ✅ Team collaboration
- ✅ Visual analytics
- ✅ Non-technical users

**See [STREAMLIT_UI.md](STREAMLIT_UI.md) for detailed UI guide.**

## 🎯 Features Deep Dive

### 1. Deep Research Engine

The agent performs 5-20+ research steps with:
- **Initial Exploration**: Broad topic understanding
- **Iterative Deepening**: Dynamic follow-up queries based on findings
- **Source Diversification**: Multiple data sources per topic
- **Research Intelligence**: Each finding informs next steps

Example research flow:
```
Query: "Analyze semiconductor companies in India"
├─ Step 1: General search - "semiconductor companies India market"
├─ Step 2: Found trend → "semiconductor manufacturing ATMP India"
├─ Step 3: Discovered company → "Tata Electronics semiconductor"
├─ Step 4: Deep dive → "India semiconductor PLI scheme impact"
└─ Step 5-10: Continue iterative exploration...
```

### 2. Sector-Specific Agents

#### IT Sector Agent
- **Domain Knowledge**: IT services, cloud computing, software
- **Key Metrics**: Utilization rate, attrition, digital revenue %
- **Companies**: Infosys, TCS, Wipro, HCL, Tech Mahindra
- **Trends**: Digital transformation, AI adoption, automation

#### Pharma Sector Agent
- **Domain Knowledge**: Drug development, R&D, healthcare
- **Key Metrics**: R&D spending %, pipeline strength, FDA approvals
- **Companies**: Sun Pharma, Dr. Reddy's, Cipla, Lupin, Biocon
- **Trends**: Biosimilars, generic drugs, regulatory landscape

### 3. Multi-Source Data Integration

**Web Search**
- Tavily AI (advanced research mode)
- SerpAPI (Google search)
- DuckDuckGo (free fallback)

**Financial APIs**
- Yahoo Finance (free, comprehensive)
- Alpha Vantage (real-time data)
- Financial Modeling Prep

**RAG System**
- ChromaDB vector database
- Sentence transformers embeddings
- Intelligent context retrieval

### 4. Financial Analysis Engine

Programmatic calculations for accuracy:
```python
# Profitability Ratios
- Gross Profit Margin
- Operating Margin
- Net Margin
- ROE, ROA, ROIC

# Valuation Metrics
- P/E, P/B, P/S Ratios
- EV/EBITDA
- PEG Ratio

# Financial Health
- Current Ratio
- Debt-to-Equity
- Interest Coverage
```

### 5. Report Generation

Comprehensive markdown reports with:
- Executive Summary
- Company/Sector Overview
- Financial Analysis (tables & metrics)
- Sector-Specific KPIs
- Key Findings
- Source Attribution
- Professional Disclaimers

## 📁 Project Structure

```
financial-research-agent/
├── src/
│   ├── main.py                      # Application entry point
│   ├── agents/
│   │   ├── __init__.py
│   │   ├── state.py                 # LangGraph state management
│   │   ├── base_agent.py            # Base agent with workflow
│   │   ├── it_sector_agent.py       # IT sector specialist
│   │   ├── pharma_sector_agent.py   # Pharma sector specialist
│   │   └── orchestrator.py          # Query routing & classification
│   ├── models/
│   │   ├── __init__.py
│   │   └── grok_client.py           # Grok AI integration
│   ├── services/
│   │   ├── __init__.py
│   │   ├── data_fetcher.py          # Web search & APIs
│   │   ├── rag_service.py           # Vector database
│   │   ├── database_service.py      # Structured data storage
│   │   ├── analysis_engine.py       # Financial calculations
│   │   └── report_generator.py      # Report creation
│   ├── config/
│   │   ├── __init__.py
│   │   └── settings.py              # Configuration management
│   └── utils/
│       ├── __init__.py
│       ├── logger.py                # Enhanced logging
│       └── config.py                # Config utilities
├── tests/                           # Unit tests
├── data/                            # Generated data storage
│   ├── chroma_db/                   # Vector database
│   └── financial_data.db            # SQLite database
├── outputs/                         # Research reports
├── logs/                            # Application logs
├── requirements.txt                 # Dependencies
├── .env.example                     # Environment template
└── README.md                        # This file
```

## 💡 Examples

### Example 1: Company Analysis

```powershell
python src/main.py --query "Analyze Infosys financial performance for Q3 2024"
```

**Research Process**:
1. Classifies as IT sector company analysis
2. Routes to IT Sector Agent
3. Performs 10-15 research steps:
   - Web search for recent news
   - Fetches financial data via yfinance
   - Analyzes quarterly results
   - Compares with peer companies
   - Identifies trends and insights
4. Generates comprehensive report

**Output**: `IT_Infosys_financial_performance_20260115_143022.md`

### Example 2: Sector Trends

```powershell
python src/main.py --query "What are emerging trends in pharmaceutical R&D?" --depth comprehensive
```

**Research Process**:
1. Classifies as Pharma sector trend analysis
2. Comprehensive research (15-20 steps):
   - Broad R&D landscape search
   - Biosimilar development trends
   - Regulatory changes
   - Top pharma companies R&D spend
   - Pipeline analysis
3. Synthesizes findings into report

### Example 3: Comparative Study

```powershell
python src/main.py --query "Compare TCS and Infosys operational efficiency"
```

**Research Process**:
1. Classifies as IT sector comparative analysis
2. Fetches data for both companies
3. Calculates comparative metrics
4. Generates side-by-side analysis

## 🛠️ Development

### Running Tests

```powershell
pytest tests/ -v
```

### Code Quality

```powershell
# Format code
black src/

# Type checking
mypy src/

# Linting
flake8 src/
```

### Adding New Sectors

1. Create new sector agent in `src/agents/`
2. Extend `SectorConfig` in `settings.py`
3. Add sector keywords for classification
4. Define sector-specific KPIs
5. Register agent in orchestrator

### Extending Data Sources

Add new data source in `src/services/data_fetcher.py`:
```python
class NewDataService:
    def fetch_data(self, query):
        # Implementation
        pass
```

## 📊 Performance Metrics

- **Average Research Time**: 30-90 seconds (depth dependent)
- **Research Steps**: 5-20 per query
- **Sources Consulted**: 15-50 per research
- **Report Length**: 1000-5000 words
- **Accuracy**: Programmatic financial calculations (100%)

## 🔒 Security & Privacy

- API keys stored in `.env` (not version controlled)
- No user data stored externally
- Local SQLite database for financial data
- ChromaDB vector store runs locally

## 🤝 Contributing

This is a production-ready financial research system. Contributions welcome for:
- New sector agents
- Additional data sources
- Enhanced analysis methods
- Report templates

## 📝 License

[Your License Here]

## 🙏 Acknowledgments

- **Grok AI (xAI)**: LLM capabilities
- **LangGraph**: Workflow orchestration
- **Tavily**: Research-grade search
- **ChromaDB**: Vector database
- **yfinance**: Financial data

## 📧 Support

For issues or questions:
- Open an issue on GitHub
- Contact: [your-email@example.com]

---

**Built with ❤️ for deep financial research**

*Last Updated: January 15, 2026*
To run the application, execute the following command:
```
python src/main.py
```

## Testing
To run the unit tests, use:
```
pytest tests/
```

## Contributing
Contributions are welcome! Please submit a pull request or open an issue for any enhancements or bug fixes.

## License
This project is licensed under the MIT License. See the LICENSE file for more details.
