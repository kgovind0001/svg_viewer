"""
Configuration management for the EPICS Archiver Appliance SVG Viewer
"""

import os
from typing import Optional, Union, List
from pydantic import Field, field_validator
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings with environment variable support"""
    
    # Server Configuration
    host: str = Field(default="0.0.0.0", env="HOST")
    port: int = Field(default=16000, env="PORT")
    reload: bool = Field(default=False, env="RELOAD", description="Enable auto-reload for development")
    
    # Archiver Appliance Configuration
    retrieval_url: str = Field(
        default="http://localhost:17668/retrieval",
        env="RETRIEVAL_URL"
    )
    
    # Static Files Configuration
    static_dir: str = Field(default="static", env="STATIC_DIR")
    templates_dir: str = Field(default="templates", env="TEMPLATES_DIR")
    
    # Logging Configuration
    log_level: str = Field(default="INFO", env="LOG_LEVEL", description="Logging level: DEBUG, INFO, WARNING, ERROR, CRITICAL")
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False

# Global settings instance
settings = Settings()
