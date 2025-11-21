from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import logging
import os

from routes.chat import chat_router
from models_service import get_models_service
import config

# Configure logging
logging.basicConfig(
    level=getattr(logging, config.LOG_LEVEL.upper()),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="React Docs Q&A API",
    description="AI models trained on React documentation for answering questions (RAG, Gemini, GPT-2)",
    version="2.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Cho phép tất cả origins
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Health check endpoint
@app.get("/")
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "message": "Chatbot API is running",
        "version": "2.0.0"
    }

# Include routers
app.include_router(chat_router)

@app.on_event("startup")
async def startup_event():
    """Initialize application on startup"""
    logger.info("Starting Chatbot API v2.0...")
    
    # Initialize models service
    try:
        models_service = get_models_service()
        available_models = models_service.get_available_models()
        logger.info(f"✅ Loaded {len(available_models)} models")
        for model in available_models:
            logger.info(f"  - {model['display_name']} ({model['name']})")
    except Exception as e:
        logger.error(f"❌ Failed to initialize models: {e}")
    
    logger.info("Chatbot API started successfully!")

@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    logger.info("Shutting down Chatbot API...")
