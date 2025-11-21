# React Documentation Q&A API

Backend API với 3 AI models được train từ React documentation để trả lời câu hỏi về React.

## 🎯 Models

1. **RAG Model** - Vector search với FAISS (nhanh, offline)
2. **Gemini Model** - Google File Search (chất lượng cao)
3. **Trained Model** - Fine-tuned GPT-2 (generate tự nhiên)

## 🚀 Quick Start

### Bước 1: Setup Environment

```bash
# Tạo virtual environment
python -m venv venv

# Activate venv
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Tạo file .env (BẮT BUỘC cho Gemini model)
cp .env.example .env
# Hoặc Windows:
copy .env.example .env

# Sửa .env và thêm API key:
# GOOGLE_API_KEY=your_actual_api_key_here
```

**Lấy API key**: https://aistudio.google.com/apikey

### Bước 2: Pretrain Models (BẮT BUỘC)

```bash
# Windows
cd pretrain_models
.\pretrain_all.ps1

# Linux/Mac
cd pretrain_models
chmod +x pretrain_all.sh
./pretrain_all.sh
```

### Bước 3: Run Server

```bash
# Đảm bảo venv đang active (nếu chưa)
# venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac

cd ..  # về root nếu đang ở pretrain_models
uvicorn main:app --reload
```

Server: http://localhost:8000

### 🔄 RAG + Gemini Flow

- RAG giờ đã đủ 3 bước Retrieval-Augmentation-Generation: sau khi FAISS tìm top-k chunks, backend tự động đẩy các đoạn đó vào **Gemini** để sinh câu trả lời bám sát context.
- Nhớ set `GOOGLE_API_KEY` trong `.env` để cả Gemini model và bước generate của RAG hoạt động.
- Một số biến optional:
  - `RAG_GEMINI_MODEL` (default `gemini-2.0-flash`)
  - `RAG_GEMINI_MAX_CHUNKS` (số chunk đưa vào prompt, default 5)
  - `RAG_GEMINI_CHUNK_CHARS` (giới hạn ký tự mỗi chunk, default 900)
  - `RAG_GEMINI_TEMPERATURE` (default 0.3)
- CLI `pretrain_models/rag_model/query.py` cũng hỗ trợ chế độ này: chỉ cần export `GOOGLE_API_KEY` rồi chạy `python query.py "your question"` để thấy phần "Gemini Grounded Answer" sau danh sách trích dẫn.

## 📖 API Usage

### Get Available Models
```bash
GET /api/models
```

### Chat với Model
```bash
POST /api/chat
{
  "text": "What is useState?",
  "model": "rag",      # or "gemini", "trained"
  "top_k": 5,          # optional, for RAG
  "max_length": 200    # optional, for Trained
}
```

### Examples

```bash
# RAG Model (fast search)
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"text": "What is useState?", "model": "rag"}'

# Gemini Model (best quality)
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"text": "Explain useEffect", "model": "gemini"}'

# Trained Model (natural text)
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"text": "What is JSX?", "model": "trained"}'
```

## 📂 Project Structure

```
chatbot-app-backend/
├── main.py                  # FastAPI app
├── config.py               # Configuration
├── models_service.py       # Lazy loader that wires wrappers together
├── services/               # Model wrappers (rag, gemini, trained)
├── utils/                  # Shared helpers (Gemini contextual generator)
├── requirements.txt        # Dependencies
├── test_api.py             # Test script
├── models/                 # Pydantic models
├── routes/                 # API routes
└── pretrain_models/        # Training scripts
  ├── rag_model/          # Vector search
  ├── gemini_model/       # File search
  └── trained_model/      # GPT-2 fine-tune
```

## 🎓 Training Data

Tất cả models được train từ **React documentation** (markdown files):
- `pretrain_models/*/content/*.md` - React docs
- Sử dụng chung 1 bộ data cho cả 3 models
- Mỗi model có cách xử lý khác nhau

## 🧪 Testing

```bash
# Test all models
python test_api.py

# Test individual model
python pretrain_models/rag_model/query.py "What is useState?"
```

## 📝 Notes

- Models phải được pretrain trước khi dùng
- Gemini cần API key và internet
- RAG & Trained hoạt động offline
- API không có authentication
- Trained model hiện fine-tune GPT-2 Medium theo dạng Q&A instructions. Có thể tinh chỉnh thêm:
  - `python pretrain_models/trained_model/pretrain.py --base-model gpt2-medium --epochs 5`
  - Tham số khác: `--max-length`, `--batch-size`, `--grad-accumulation`, `--min-section-words`
  - GPU RTX 3050 Ti chạy được nhờ batch size nhỏ + gradient checkpointing (mặc định đã bật)