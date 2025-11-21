# Pretrain Models - React Documentation

Scripts để pretrain 3 models khác nhau sử dụng React documentation.

## 🚀 Quick Start

### Windows:
```powershell
cd pretrain_models
.\pretrain_all.ps1
```

### Linux/Mac:
```bash
cd pretrain_models
chmod +x pretrain_all.sh
./pretrain_all.sh
```

## 📂 Cấu trúc

```
pretrain_models/
├── rag_model/
│   ├── pretrain.py             # Script pretrain RAG
│   ├── query.py                # Test query
│   └── artifacts/              # Output: embeddings, FAISS index
├── gemini_model/
│   ├── pretrain.py             # Setup Gemini File Search
│   ├── query.py                # Test query
│   └── config/                 # Output: store config
└── trained_model/
    ├── pretrain.py             # Fine-tune GPT-2
    ├── query.py                # Test query
    └── artifacts/              # Output: model weights
```

## 🎯 3 Models

### 1. RAG Model (⚡ 2-5 phút)
- Tạo embeddings + FAISS index
- Fast similarity search
```bash
cd rag_model
pip install sentence-transformers faiss-cpu pandas
python pretrain.py
python query.py "What is useState?"
```

### 2. Gemini File Search (⚡ 5-10 phút)
- Upload files lên Google File Search
- Cần GOOGLE_API_KEY
```bash
cd gemini_model
pip install google-genai
export GOOGLE_API_KEY=your_key  # hoặc $env:GOOGLE_API_KEY="..." trên Windows
python pretrain.py
python query.py "What is useState?"
```

### 3. Trained Model (🐢 30-60 phút)
- Fine-tune GPT-2 trên React docs
- Cần GPU để train nhanh
```bash
cd trained_model
pip install torch transformers
python pretrain.py
python query.py "What is useState?"
```

## 📊 So sánh

| Model | Setup Time | Query Speed | Quality | Offline | Cost |
|-------|-----------|-------------|---------|---------|------|
| **RAG** | 2-5 min | ⚡⚡⚡ <50ms | ⭐⭐⭐ | ✅ | Free |
| **Gemini** | 5-10 min | ⚡⚡ ~1-2s | ⭐⭐⭐⭐⭐ | ❌ | API |
| **Trained** | 30-60 min | ⚡ ~2-5s | ⭐⭐⭐⭐ | ✅ | Free |

## ✅ Kiểm tra pretrain thành công

```
pretrain_models/
├── rag_model/artifacts/        ✅ embeddings.npy, faiss.index, documents.pkl
├── gemini_model/config/        ✅ store_name.txt, metadata.json
└── trained_model/artifacts/    ✅ model/, tokenizer/, metadata.json
```

## 🔧 Troubleshooting

**RAG không chạy?**
- `pip install sentence-transformers faiss-cpu`
- Cần ~1GB RAM

**Gemini setup failed?**
- Kiểm tra GOOGLE_API_KEY
- Verify tại: https://aistudio.google.com/apikey

**Trained Model quá chậm?**
- Cần GPU (CUDA)
- Hoặc giảm epochs trong pretrain.py
- CPU chậm hơn 10-20x

## 🚀 Sau khi pretrain

```bash
cd ..  # về root
uvicorn main:app --reload
```

Backend tự động load models đã pretrain!
