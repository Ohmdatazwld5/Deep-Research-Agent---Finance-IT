# Quick Start Guide 🚀

Get started with the Financial Deep Research Agent in 5 minutes!

## 🎯 Choose Your Interface

### Option A: Streamlit Web UI (Recommended) ⭐
**Beautiful visual interface with charts and progress tracking**

```powershell
# After installation (see below), run:
streamlit run streamlit_app.py
```
Then open browser to: **http://localhost:8501**

### Option B: Command Line Interface
**Fast and scriptable for automation**

```powershell
python src/main.py
```

---

## Step 1: Installation (2 minutes)

```powershell
# Clone and navigate to project
cd "D:\Deep Research Agent\financial-research-agent"

# Create virtual environment
python -m venv venv

# Activate virtual environment
.\venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

## Step 2: Configuration (2 minutes)

1. **Get xAI API Key** (Required)
   - Visit: https://console.x.ai/
   - Sign up and get your API key
   - Free tier available!

2. **Get Tavily API Key** (Recommended)
   - Visit: https://tavily.com/
   - Sign up for free tier
   - Provides better search results

3. **Create .env file**
   ```powershell
   # Copy example file
   copy .env.example .env
   
   # Edit .env file and add:
   # XAI_API_KEY=your_xai_key_here
   # TAVILY_API_KEY=your_tavily_key_here
   ```

## Step 3: Validate Setup (30 seconds)

```powershell
python src/main.py --validate
```

You should see:
```
✓ Grok API connection successful
✓ Environment validation passed
```

## Step 4: Run Your First Research (30 seconds)

### 🌐 Option A: Streamlit UI (Recommended for First Time)
```powershell
streamlit run streamlit_app.py
```
- Opens in browser at http://localhost:8501
- Beautiful visual interface
- Real-time progress tracking
- Interactive charts and analytics

### 🖥️ Option B: CLI - Demo Mode
```powershell
python src/main.py --demo
```

### 🖥️ Option C: CLI - Interactive Mode
```powershell
python src/main.py
```
Then enter a query like:
```
🔍 Enter your research query: Analyze Infosys financial performance
📊 Research depth [deep]: deep
```

### 🖥️ Option D: CLI - Single Query
```powershell
python src/main.py --query "What are the trends in IT sector?"
```

## What to Expect

The agent will:
1. ✅ Classify your query (IT or Pharma sector)
2. ✅ Generate a research plan
3. ✅ Execute 5-20 research steps
4. ✅ Fetch financial data
5. ✅ Analyze and synthesize findings
6. ✅ Generate a comprehensive report

**Example Output:**
```
✅ RESEARCH COMPLETED SUCCESSFULLY
================================================================================
📄 Report saved to: outputs/IT_Infosys_analysis_20260115_143022.md
⏱️  Duration: 45.23 seconds
🔬 Research steps: 12
📚 Sources consulted: 25

💡 Key Findings:
   1. Analyzed 3 IT companies: Infosys, TCS, Wipro
   2. Conducted 12 research steps across 3 iterations
   3. Gathered insights from 25 sources
   ...
```

## Sample Queries to Try

### IT Sector
```
"Analyze TCS Q3 earnings"
"Compare Infosys and Wipro margins"
"What are cloud revenue trends for Indian IT companies?"
```

### Pharma Sector
```
"Sun Pharma R&D spending analysis"
"Compare generic drug portfolios of top pharma companies"
"What are biosimilar trends in India?"
```

## Troubleshooting

### Issue: "XAI_API_KEY is required"
**Solution:** Make sure `.env` file exists with valid API key

### Issue: "No search provider configured"
**Solution:** Add TAVILY_API_KEY or the system will use free DuckDuckGo

### Issue: Import errors
**Solution:** Make sure virtual environment is activated:
```powershell
.\venv\Scripts\activate
```

## Next Steps

1. 📖 Read full [README.md](README.md) for detailed documentation
2. 🎯 Try different research depths: `--depth comprehensive`
3. 🔧 Customize settings in `src/config/settings.py`
4. 📊 Check generated reports in `outputs/` folder
5. 📝 View logs in `logs/` folder for debugging

## Need Help?

- Check logs: `logs/research_agent.log`
- Run with verbose mode: `python src/main.py -v`
- Validate environment: `python src/main.py --validate`

---

**Happy Researching! 🎉**
