from pydantic import BaseModel
from typing import Optional

class ChatMessage(BaseModel):
    text: str
    model: str  # 'rag', 'gemini', or 'trained'
    top_k: Optional[int] = 5  # Chỉ dùng cho RAG model
    max_length: Optional[int] = 200  # Chỉ dùng cho Trained model
