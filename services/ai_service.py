"""
AI Assistant Service for processing chat messages and generating responses
"""

import logging
from datetime import datetime
from typing import List, Dict, Any, Optional

from models.ai_models import ChatRequest, ChatResponse, ViewerContext

logger = logging.getLogger(__name__)


class AIAssistantService:
    """
    AI Assistant Message Processor
    
    This class handles the processing of user messages and generates responses.
    You can customize this to integrate with your preferred AI service.
    """
    
    def __init__(self):
        self.conversation_history: List[Dict[str, Any]] = []
        
    async def process_message(self, request: ChatRequest) -> ChatResponse:
        """
        Process a user message and generate an AI response
        
        Args:
            request: Chat request containing message and context
            
        Returns:
            ChatResponse: Response containing the AI's reply
        """
        try:
            # Add user message to conversation history
            self.conversation_history.append({
                'role': 'user',
                'content': request.message,
                'timestamp': datetime.now().isoformat()
            })
            
            # Generate response based on message content and context
            response = self._generate_response(request.message, request.context)
            
            # Add AI response to conversation history
            self.conversation_history.append({
                'role': 'assistant',
                'content': response,
            })
            
            # Limit conversation history to prevent memory issues
            if len(self.conversation_history) > 20:
                self.conversation_history = self.conversation_history[-20:]
            
            return ChatResponse(
                response=response,
            )
            
        except Exception as e:
            logger.error(f"Error processing message: {str(e)}")
            return ChatResponse(
                response="I'm sorry, I encountered an error processing your message. Please try again.",
            )
    
    def _generate_response(self, user_message: str, context: Optional[ViewerContext] = None) -> str:
        """
        Generate an AI response based on the user message and context
        
        This is where you would integrate with your AI service.
        For now, it provides rule-based responses for common EPICS-related queries.
        """
 
        return "Processing your request"
