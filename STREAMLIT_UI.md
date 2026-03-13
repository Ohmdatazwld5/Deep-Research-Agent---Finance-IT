# 🚀 Streamlit UI Quick Start

Beautiful web interface for your Financial Deep Research Agent!

## Installation

### 1. Install Streamlit dependencies

```powershell
# Make sure virtual environment is activated
.\venv\Scripts\activate

# Install new UI dependencies
pip install streamlit==1.39.0 plotly==5.24.1 altair==5.4.1
```

Or reinstall all requirements:
```powershell
pip install -r requirements.txt
```

## Running the UI

### Method 1: Quick Launch

```powershell
streamlit run streamlit_app.py
```

### Method 2: With Custom Port

```powershell
streamlit run streamlit_app.py --server.port 8501
```

### Method 3: With Custom Address

```powershell
streamlit run streamlit_app.py --server.address localhost
```

## First Launch

When you run the command, you'll see:

```
  You can now view your Streamlit app in your browser.

  Local URL: http://localhost:8501
  Network URL: http://192.168.x.x:8501
```

**Click the Local URL** or open your browser to `http://localhost:8501`

## UI Features

### 📋 **4 Main Tabs**

#### 1. 🔍 **New Research**
- Enter your financial research query
- Choose research depth (quick/standard/deep/comprehensive)
- Real-time progress tracking
- See example queries for inspiration

**Example Queries:**
```
- Analyze Infosys financial performance
- Compare TCS and Wipro profitability  
- IT sector trends in India
- What are the key metrics for Sun Pharma?
```

#### 2. 📄 **Report Viewer**
- View generated markdown reports
- Download reports as .md files
- See research metadata (duration, depth, word count)
- Access previous research history

#### 3. 📊 **Analytics**
- Research duration trends over time
- Research depth distribution (pie chart)
- Total researches, avg duration, word counts
- Recent queries table

#### 4. 🔧 **Settings**
- API connection status (Grok, Tavily)
- Research configuration display
- Database status
- System actions (reload, clear history, view logs)

### 🎨 **Sidebar Features**

- **Research Depth Selector**: Choose quick, standard, deep, or comprehensive
- **Sector Filter**: Filter by IT, Pharma, or other sectors
- **System Status**: Real-time metrics and API health
- **Quick Stats**: Total queries, active sectors

## Usage Workflow

### Step 1: Enter Query
```
Go to "New Research" tab
↓
Type your query in the text area
↓
Select research depth from sidebar
```

### Step 2: Run Research
```
Click "🚀 Start Research"
↓
Watch progress bar (real-time updates)
↓
See completion message
```

### Step 3: View Results
```
Auto-switch to "Report Viewer" tab
↓
Read the full markdown report
↓
Download if needed
```

### Step 4: Track Analytics
```
Go to "Analytics" tab
↓
See charts and metrics
↓
Analyze research patterns
```

## Screenshots Walkthrough

### Home Screen
- Clean, professional UI with gradient headers
- 4 intuitive tabs for different functions
- Sidebar with configuration options

### Research in Progress
- Real-time progress bar
- Status updates (analyzing, gathering data, etc.)
- Estimated completion tracking

### Report Display
- Formatted markdown with syntax highlighting
- Metadata cards showing duration, depth, etc.
- One-click download button

### Analytics Dashboard
- Interactive Plotly charts
- Duration trend line graph
- Depth distribution pie chart
- Recent queries table

## Customization

### Change Theme

Edit `.streamlit/config.toml` (create if doesn't exist):

```toml
[theme]
primaryColor = "#667eea"
backgroundColor = "#ffffff"
secondaryBackgroundColor = "#f0f2f6"
textColor = "#262730"
font = "sans serif"
```

### Change Port

```powershell
streamlit run streamlit_app.py --server.port 8080
```

### Auto-Open Browser

```powershell
streamlit run streamlit_app.py --server.headless false
```

## Troubleshooting

### Issue: "ModuleNotFoundError: No module named 'streamlit'"

**Solution:**
```powershell
pip install streamlit plotly altair
```

### Issue: Port already in use

**Solution:**
```powershell
# Use different port
streamlit run streamlit_app.py --server.port 8502
```

### Issue: Can't connect to agents

**Solution:**
1. Check `.env` file has `XAI_API_KEY`
2. Verify virtual environment is activated
3. Check "Settings" tab for API status

### Issue: Browser doesn't open automatically

**Solution:**
Manually open: `http://localhost:8501`

## Advanced Features

### 1. Deploy to Cloud

```powershell
# Deploy to Streamlit Cloud (free)
# 1. Push code to GitHub
# 2. Visit share.streamlit.io
# 3. Connect your repo
# 4. Add secrets (API keys) in settings
```

### 2. Run in Background

```powershell
# Windows (PowerShell)
Start-Process streamlit run streamlit_app.py -WindowStyle Hidden
```

### 3. Access from Other Devices

```powershell
# Run with network access
streamlit run streamlit_app.py --server.address 0.0.0.0
# Then access from phone/tablet: http://YOUR_PC_IP:8501
```

## Keyboard Shortcuts

- `Ctrl + R` - Rerun app
- `Ctrl + Shift + R` - Clear cache and rerun
- `/` - Focus on search (in sidebar)
- `Esc` - Close dialogs

## Tips & Best Practices

### ✅ **DO:**
- Use "deep" or "comprehensive" for detailed analysis
- Download important reports for future reference
- Check Analytics tab to optimize research depth
- Monitor API status in Settings tab

### ❌ **DON'T:**
- Don't refresh browser during research (will lose progress)
- Don't close terminal while app is running
- Don't run multiple instances on same port

## Next Steps

1. ✅ Run the UI: `streamlit run streamlit_app.py`
2. ✅ Try demo queries in "New Research" tab
3. ✅ Explore analytics after running several queries
4. ✅ Customize theme in `.streamlit/config.toml`
5. ✅ Consider deploying to Streamlit Cloud for team access

## Comparison: CLI vs Streamlit UI

| Feature | CLI | Streamlit UI |
|---------|-----|--------------|
| **Ease of Use** | ⭐⭐⭐ | ⭐⭐⭐⭐⭐ |
| **Visualization** | ❌ | ✅ Charts & Graphs |
| **Progress Tracking** | Text only | Visual progress bar |
| **Report Access** | File system | In-app viewer |
| **Analytics** | Manual | Auto-generated |
| **Multi-user** | ❌ | ✅ Team access |
| **Speed** | Faster | Slightly slower |
| **Automation** | ✅ Scriptable | ⚠️ Limited |

**Recommendation:** Use **Streamlit UI** for demos, presentations, and exploration. Use **CLI** for automation and batch processing.

---

**🎉 Enjoy your beautiful research interface!**
