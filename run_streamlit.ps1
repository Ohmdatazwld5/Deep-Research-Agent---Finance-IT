# Financial Research Agent - Streamlit Launcher
# Ensures Streamlit runs from virtual environment with all dependencies

param(
    [int]$Port = 8502
)

Write-Host "🚀 Starting Financial Research Agent..." -ForegroundColor Cyan
Write-Host "Port: $Port" -ForegroundColor Green

# Stop any existing Streamlit processes
Write-Host "🛑 Stopping existing Streamlit processes..." -ForegroundColor Yellow
Get-Process | Where-Object {$_.ProcessName -like '*streamlit*'} | Stop-Process -Force -ErrorAction SilentlyContinue

# Check if virtual environment exists
if (-not (Test-Path "venv\Scripts\streamlit.exe")) {
    Write-Host "❌ Virtual environment not found or Streamlit not installed" -ForegroundColor Red
    Write-Host "Run: python -m venv venv && venv\Scripts\pip install streamlit" -ForegroundColor Yellow
    exit 1
}

Write-Host "✅ Using virtual environment: venv" -ForegroundColor Green

# Start Streamlit from venv
Write-Host "🌟 Starting Streamlit from virtual environment..." -ForegroundColor Cyan
& ".\venv\Scripts\streamlit.exe" run streamlit_app.py --server.port $Port

Write-Host "🎉 Streamlit started successfully!" -ForegroundColor Green
Write-Host "🌐 Open browser at: http://localhost:$Port" -ForegroundColor Cyan
