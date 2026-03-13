# Install new RAG features
# Run this in your activated virtual environment

Write-Host "📦 Installing RAG Enhancement Dependencies..." -ForegroundColor Cyan

# Install hybrid search
pip install rank-bm25==0.2.2

# Install table extraction
pip install pdfplumber==0.11.4

# Install Excel support
pip install openpyxl==3.1.5 xlrd==2.0.1

Write-Host "`n✅ Installation complete!" -ForegroundColor Green
Write-Host "`n📊 New features available:" -ForegroundColor Yellow
Write-Host "  • Hybrid Search (semantic + keyword)" -ForegroundColor White
Write-Host "  • Excel/CSV file upload" -ForegroundColor White
Write-Host "  • PDF table extraction" -ForegroundColor White
Write-Host "  • Document auto-summarization" -ForegroundColor White
Write-Host "  • User feedback tracking" -ForegroundColor White
Write-Host "  • Similarity score visualization" -ForegroundColor White

Write-Host "`n🚀 Restart Streamlit to use new features:" -ForegroundColor Cyan
Write-Host "  streamlit run streamlit_app.py --server.port 8502" -ForegroundColor White
