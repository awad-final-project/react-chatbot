"""
Models Service - Quản lý các AI models
Hỗ trợ 3 models với React Documentation:
- RAG Model: Vector search với FAISS
- Gemini Model: Google File Search
- Trained Model: Fine-tuned GPT-2
"""

from typing import Any, Dict, List
from pathlib import Path
import logging

from services.rag_model import RAGModelWrapper
from services.gemini_model import GeminiModelWrapper
from services.trained_model import TrainedModelWrapper

logger = logging.getLogger(__name__)


class ModelsService:
    """Service quản lý tất cả các AI models"""
    
    def __init__(self):
        self.models = {}
        self._initialize_models()
    
    def _initialize_models(self):
        """Khởi tạo tất cả các models"""
        
        # 1. RAG Model
        try:
            rag_artifacts = "./pretrain_models/rag_model/artifacts"
            if Path(rag_artifacts).exists():
                self.models['rag'] = RAGModelWrapper(rag_artifacts)
            else:
                logger.warning(f"⚠️ RAG artifacts not found at {rag_artifacts}")
                self.models['rag'] = None
        except Exception as e:
            logger.error(f"❌ Failed to load RAG Model: {e}")
            self.models['rag'] = None
        
        # 2. Gemini Model
        try:
            gemini_config = "./pretrain_models/gemini_model/config"
            if Path(gemini_config).exists():
                self.models['gemini'] = GeminiModelWrapper(gemini_config)
            else:
                logger.warning(f"⚠️ Gemini config not found at {gemini_config}")
                self.models['gemini'] = None
        except Exception as e:
            logger.error(f"❌ Failed to load Gemini Model: {e}")
            self.models['gemini'] = None
        
        # 3. Trained Model
        try:
            trained_artifacts = "./pretrain_models/trained_model/artifacts"
            if Path(trained_artifacts).exists():
                self.models['trained'] = TrainedModelWrapper(trained_artifacts)
            else:
                logger.warning(f"⚠️ Trained model artifacts not found at {trained_artifacts}")
                self.models['trained'] = None
        except Exception as e:
            logger.error(f"❌ Failed to load Trained Model: {e}")
            self.models['trained'] = None
    
    def query(self, model_name: str, query_text: str, **kwargs) -> Dict[str, Any]:
        """
        Gửi query đến model được chọn
        
        Args:
            model_name: 'rag', 'gemini', hoặc 'trained'
            query_text: Câu hỏi
            **kwargs: Tham số bổ sung (top_k cho RAG, max_length cho Trained)
        """
        if model_name not in ['rag', 'gemini', 'trained']:
            return {
                "error": f"Unknown model: {model_name}",
                "available_models": self.get_available_models()
            }
        
        if self.models.get(model_name) is None:
            return {
                "error": f"Model '{model_name}' is not available. Please run pretrain script first.",
                "model": model_name
            }
        
        try:
            # Query appropriate model
            if model_name == 'rag':
                top_k = kwargs.get('top_k', 5)
                return self.models['rag'].query(query_text, top_k=top_k)
            elif model_name == 'gemini':
                result = self.models['gemini'].query(query_text)
                rag_model = self.models.get('rag')
                if rag_model is not None:
                    result['references'] = rag_model.get_references(query_text, top_k=3)
                return result
            elif model_name == 'trained':
                max_length = kwargs.get('max_length', 200)
                return self.models['trained'].query(query_text, max_length=max_length)
        except Exception as e:
            logger.error(f"Query error for {model_name}: {e}")
            return {
                "error": f"Query failed: {str(e)}",
                "model": model_name
            }
    
    def get_available_models(self) -> list:
        """Trả về danh sách các models khả dụng"""
        available = []
        
        if self.models.get('rag') is not None:
            available.append({
                "name": "rag",
                "display_name": "RAG Model (Vector Search)",
                "description": "Fast vector search với FAISS - tìm documents liên quan",
                "status": "available",
                "source": "React Documentation"
            })
        
        if self.models.get('gemini') is not None:
            available.append({
                "name": "gemini",
                "display_name": "Gemini File Search",
                "description": "Google Gemini với file search - chất lượng cao nhất",
                "status": "available",
                "source": "React Documentation"
            })
        
        if self.models.get('trained') is not None:
            available.append({
                "name": "trained",
                "display_name": "Trained Model (GPT-2)",
                "description": "Fine-tuned GPT-2 - generate text tự nhiên",
                "status": "available",
                "source": "React Documentation"
            })
        
        return available
    
    def get_model_info(self, model_name: str) -> Dict[str, Any]:
        """Lấy thông tin chi tiết về một model"""
        if self.models.get(model_name) is None:
            return {"error": "Model not available"}
        
        if model_name == 'rag':
            return self.models['rag'].metadata
        elif model_name == 'gemini':
            return self.models['gemini'].metadata
        elif model_name == 'trained':
            return self.models['trained'].metadata
        else:
            return {"error": "Unknown model"}


# Global instance
_models_service = None

def get_models_service() -> ModelsService:
    """Get hoặc tạo models service instance"""
    global _models_service
    if _models_service is None:
        _models_service = ModelsService()
    return _models_service
