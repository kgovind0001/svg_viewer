"""
Pydantic models for AI Assistant functionality
"""

from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from datetime import datetime


class TimeRange(BaseModel):
    """Time range model for viewer context"""
    start: Optional[str] = None
    end: Optional[str] = None


class ViewerContext(BaseModel):
    """Viewer context model for AI assistant"""
    current_pvs: List[str] = Field(default_factory=list, alias="currentPVs")
    time_range: Optional[TimeRange] = Field(default=None, alias="timeRange")

    class Config:
        allow_population_by_field_name = True


class ChatRequest(BaseModel):
    """Chat request model"""
    message: str = Field(..., min_length=1, max_length=1000)
    context: Optional[ViewerContext] = None


class ChatResponse(BaseModel):
    """Chat response model"""
    response: str