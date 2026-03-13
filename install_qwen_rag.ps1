# Installation script for Qwen RAG dependencies
# Run this after activating your virtual environment

Write-Host "🔧 Installing Qwen RAG System Dependencies..." -ForegroundColor Cyan

# Check if virtual environment is activated
if (-not $env:VIRTUAL_ENV) {
    Write-Host "⚠️ Virtual environment not activated!" -ForegroundColor Yellow
    Write-Host "Run: .\venv\Scripts\Activate" -ForegroundColor Yellow
    exit 1
}

Write-Host "`n📦 Installing Python packages..." -ForegroundColor Green

# Install core dependencies
$packages = @(
    "phidata>=2.0.0",
    "langchain-qdrant>=0.2.0",
    "qdrant-client>=1.7.0",
    "ollama>=0.1.0",
    "langchain-text-splitters>=0.3.0",
    "beautifulsoup4>=4.12.0",
    "lxml>=5.0.0"
)

foreach ($package in $packages) {
    Write-Host "Installing $package..." -ForegroundColor Cyan
    pip install $package --quiet
    if ($LASTEXITCODE -eq 0) {
        Write-Host "  ✅ $package installed" -ForegroundColor Green
    } else {
        Write-Host "  ❌ Failed to install $package" -ForegroundColor Red
    }
}

Write-Host "`n✅ Python dependencies installed!" -ForegroundColor Green

# Check Ollama
Write-Host "`n🤖 Checking Ollama..." -ForegroundColor Cyan
$ollamaInstalled = Get-Command ollama -ErrorAction SilentlyContinue

if ($ollamaInstalled) {
    Write-Host "  ✅ Ollama is installed" -ForegroundColor Green
    Write-Host "  📥 Pulling qwen3:1.7b model..." -ForegroundColor Cyan
    ollama pull qwen3:1.7b
} else {
    Write-Host "  ⚠️ Ollama not found!" -ForegroundColor Yellow
    Write-Host "  Install from: https://ollama.ai/download" -ForegroundColor Yellow
}

# Check Docker
Write-Host "`n🐳 Checking Docker..." -ForegroundColor Cyan
$dockerInstalled = Get-Command docker -ErrorAction SilentlyContinue

if ($dockerInstalled) {
    Write-Host "  ✅ Docker is installed" -ForegroundColor Green
    
    # Check if Qdrant is running
    $qdrantRunning = docker ps --format '{{.Names}}' | Select-String "qdrant"
    
    if ($qdrantRunning) {
        Write-Host "  ✅ Qdrant container is already running" -ForegroundColor Green
    } else {
        Write-Host "  🚀 Starting Qdrant container..." -ForegroundColor Cyan
        docker run -d -p 6333:6333 --name qdrant qdrant/qdrant
        if ($LASTEXITCODE -eq 0) {
            Write-Host "  ✅ Qdrant started on http://localhost:6333" -ForegroundColor Green
        } else {
            Write-Host "  ⚠️ Failed to start Qdrant. You may need to pull the image first:" -ForegroundColor Yellow
            Write-Host "     docker pull qdrant/qdrant" -ForegroundColor Yellow
        }
    }
} else {
    Write-Host "  ⚠️ Docker not found!" -ForegroundColor Yellow
    Write-Host "  Install from: https://www.docker.com/products/docker-desktop" -ForegroundColor Yellow
}

Write-Host "`n✅ Installation complete!" -ForegroundColor Green
Write-Host "`n📋 Next steps:" -ForegroundColor Cyan
Write-Host "  1. Run: streamlit run streamlit_app.py" -ForegroundColor White
Write-Host "  2. Navigate to the RAG tab (tab 3)" -ForegroundColor White
Write-Host "  3. Upload PDFs or enter URLs" -ForegroundColor White
Write-Host "  4. Start querying your documents!" -ForegroundColor White
Write-Host "`n📖 See QWEN_RAG_SETUP.md for full documentation" -ForegroundColor Cyan
