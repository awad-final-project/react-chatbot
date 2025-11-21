from fastapi import APIRouter, HTTPException
from models.chat import ChatMessage
from models_service import get_models_service

chat_router = APIRouter()

@chat_router.post("/api/chat")
async def chat(msg: ChatMessage):
    """
    API endpoint để chat với AI models
    
    Body parameters:
    - text: Câu hỏi/truy vấn
    - model: Tên model ('rag', 'gemini', hoặc 'trained')
    - top_k (optional): Số lượng kết quả (chỉ cho RAG model)
    - max_length (optional): Độ dài response (chỉ cho Trained model)
    """
    if not msg.text:
        raise HTTPException(status_code=400, detail="Query text is required")
    
    if not msg.model:
        raise HTTPException(status_code=400, detail="Model selection is required")
    
    # Lấy models service
    models_service = get_models_service()
    
    # Query model với các tham số bổ sung
    kwargs = {}
    if msg.model == 'rag' and msg.top_k:
        kwargs['top_k'] = msg.top_k
    if msg.model == 'trained' and msg.max_length:
        kwargs['max_length'] = msg.max_length
    
    result = models_service.query(msg.model, msg.text, **kwargs)
    
    # Kiểm tra lỗi
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    
    return result

@chat_router.get("/api/models")
async def get_models():
    """Lấy danh sách các models khả dụng"""
    models_service = get_models_service()
    return {
        "models": models_service.get_available_models()
    }

@chat_router.get("/api/models/{model_name}")
async def get_model_info(model_name: str):
    """Lấy thông tin chi tiết về một model"""
    models_service = get_models_service()
    info = models_service.get_model_info(model_name)
    
    if "error" in info:
        raise HTTPException(status_code=404, detail=info["error"])
    
    return info
