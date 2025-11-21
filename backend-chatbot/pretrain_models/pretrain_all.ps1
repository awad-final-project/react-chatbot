# Pretrain All Models Script (Windows)
# Run this script to pretrain all 3 models

Write-Host "======================================" -ForegroundColor Cyan
Write-Host "Pretrain All Models" -ForegroundColor Cyan
Write-Host "======================================" -ForegroundColor Cyan
Write-Host ""

# Check Python
try {
    python --version | Out-Null
} catch {
    Write-Host "ERROR: Python not found! Please install Python first." -ForegroundColor Red
    exit 1
}

# Check .env file
if (-Not (Test-Path "../.env")) {
    Write-Host "WARNING: .env file not found in root directory!" -ForegroundColor Yellow
    Write-Host "   Gemini model will fail without GOOGLE_API_KEY" -ForegroundColor Yellow
    Write-Host "   Create .env from .env.example and add your API key" -ForegroundColor Yellow
    Write-Host ""
}

Write-Host "Installing dependencies..." -ForegroundColor Yellow
pip install -r requirements.txt
Write-Host ""

# 1. RAG Model
Write-Host "======================================" -ForegroundColor Cyan
Write-Host "1. Pretrain RAG Model" -ForegroundColor Cyan
Write-Host "======================================" -ForegroundColor Cyan
$_ragArtifact = Join-Path "rag_model" "artifacts/faiss.index"
if (Test-Path $_ragArtifact) {
    Write-Host "✅ RAG artifacts found at $_ragArtifact - skipping" -ForegroundColor Green
} else {
    Set-Location rag_model
    python pretrain.py
    if ($LASTEXITCODE -ne 0) {
        Write-Host "ERROR: RAG model pretrain failed!" -ForegroundColor Red
        Set-Location ..
        exit 1
    }
    Set-Location ..
}
Write-Host ""

# 2. Gemini Model
Write-Host "======================================" -ForegroundColor Cyan
Write-Host "2. Setup Gemini File Search" -ForegroundColor Cyan
Write-Host "======================================" -ForegroundColor Cyan
$_geminiArtifact = Join-Path "gemini_model" "config/metadata.json"
if (Test-Path $_geminiArtifact) {
    Write-Host "✅ Gemini config found at $_geminiArtifact - skipping" -ForegroundColor Green
} else {
    Set-Location gemini_model
    python pretrain.py
    if ($LASTEXITCODE -ne 0) {
        Write-Host "WARNING: Gemini setup failed - check API key" -ForegroundColor Yellow
    }
    Set-Location ..
}
Write-Host ""

# 3. Trained Model
Write-Host "======================================" -ForegroundColor Cyan
Write-Host "3. Train GPT-2 Model" -ForegroundColor Cyan
Write-Host "======================================" -ForegroundColor Cyan
$_trainedArtifact = Join-Path "trained_model" "artifacts/metadata.json"
if (Test-Path $_trainedArtifact) {
    Write-Host "✅ Trained model artifacts found at $_trainedArtifact - skipping" -ForegroundColor Green
} else {
    Set-Location trained_model
    python pretrain.py
    if ($LASTEXITCODE -ne 0) {
        Write-Host "WARNING: Model training failed - needs more time/resources" -ForegroundColor Yellow
    }
    Set-Location ..
}
Write-Host ""

Write-Host "======================================" -ForegroundColor Green
Write-Host "Pretrain completed!" -ForegroundColor Green
Write-Host "======================================" -ForegroundColor Green
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Yellow
Write-Host "  1. Test models: python rag_model/query.py 'What is useState?'"
Write-Host "  2. Start backend: cd .. ; uvicorn main:app --reload"
Write-Host ""
