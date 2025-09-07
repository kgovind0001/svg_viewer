"""
AI Assistant API routes
"""

import logging
from fastapi import APIRouter, HTTPException, Depends
from fastapi.responses import JSONResponse

from models.ai_models import ChatRequest, ChatResponse
from services.ai_service import AIAssistantService

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/ai", tags=["AI Assistant"])

# Dependency to get AI service instance
def get_ai_service() -> AIAssistantService:
    return AIAssistantService()


@router.post("/chat", response_model=ChatResponse)
async def chat(
    request: ChatRequest,
    ai_service: AIAssistantService = Depends(get_ai_service)
):
    """
    Main chat endpoint for AI assistant
    """
    try:
        logger.info(f"Processing message: {request.message[:100]}...")
        if request.context:
            logger.info(f"Context: {request.context.dict()}")
        
        # Process the message
        response = await ai_service.process_message(request)
        
        return response
        
    except Exception as e:
        logger.error(f"Error in chat endpoint: {str(e)}")
        return ChatResponse(
            response="Internal server error"
        )