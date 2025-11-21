#!/bin/bash
# Pretrain All Models Script
# Chạy script này để pretrain tất cả 3 models

echo "======================================"
echo "🚀 Pretrain All Models"
echo "======================================"
echo ""

# Check Python
if ! command -v python &> /dev/null
then
    echo "❌ Python not found! Please install Python first."
    exit 1
fi

# Check .env file
if [ ! -f "../.env" ]; then
    echo "⚠️  Warning: .env file not found in root directory!"
    echo "   Gemini model will fail without GOOGLE_API_KEY"
    echo "   Create .env from .env.example and add your API key"
    echo ""
fi

echo "📦 Installing dependencies..."
pip install -r requirements.txt
echo ""

# 1. RAG Model
echo "======================================"
echo "1️⃣  Pretrain RAG Model"
echo "======================================"
RAG_ARTIFACT="rag_model/artifacts/faiss.index"
if [ -f "$RAG_ARTIFACT" ]; then
    echo "✅ RAG artifacts found at $RAG_ARTIFACT — skipping (delete artifacts to retrain)."
else
    cd rag_model
    python pretrain.py
    if [ $? -ne 0 ]; then
        echo "❌ RAG model pretrain failed!"
        exit 1
    fi
    cd ..
fi
echo ""

# 2. Gemini Model
echo "======================================"
echo "2️⃣  Setup Gemini File Search"
echo "======================================"
GEMINI_ARTIFACT="gemini_model/config/metadata.json"
if [ -f "$GEMINI_ARTIFACT" ]; then
    echo "✅ Gemini config detected at $GEMINI_ARTIFACT — skipping setup."
else
    cd gemini_model
    python pretrain.py
    if [ $? -ne 0 ]; then
        echo "⚠️  Gemini setup failed! (May need API key)"
    fi
    cd ..
fi
echo ""

# 3. Trained Model
echo "======================================"
echo "3️⃣  Train GPT-2 Model"
echo "======================================"
TRAINED_ARTIFACT="trained_model/artifacts/metadata.json"
if [ -f "$TRAINED_ARTIFACT" ]; then
    echo "✅ Trained model artifacts detected at $TRAINED_ARTIFACT — skipping fine-tune step."
else
    cd trained_model
    python pretrain.py
    if [ $? -ne 0 ]; then
        echo "⚠️  Model training failed! (May need more time/resources)"
    fi
    cd ..
fi
echo ""

echo "======================================"
echo "✅ Pretrain completed!"
echo "======================================"
echo ""
echo "📝 Next steps:"
echo "  1. Test models: python rag_model/query.py 'What is useState?'"
echo "  2. Start backend: cd .. && uvicorn main:app --reload"
echo ""
