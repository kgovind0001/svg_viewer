"""
Main FastAPI application for the EPICS Archiver Appliance SVG Viewer
"""

import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
import os

from core.config import settings
from api import ai_router, proxy_router

# Configure logging
logging.basicConfig(
    level=getattr(logging, settings.log_level.upper()),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager"""
    # Startup
    logger.info("Starting EPICS Archiver Appliance SVG Viewer")
    logger.info(f"Server will run on {settings.host}:{settings.port}")
    logger.info(f"Retrieval URL: {settings.retrieval_url}")
    yield
    logger.info("Shutting down EPICS Archiver Appliance SVG Viewer")


# Create FastAPI application
app = FastAPI(
    title="EPICS Archiver Appliance SVG Viewer",
    description="A professional SVG viewer with AI assistant for EPICS Archiver Appliance data",
    version="2.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins="*",
    allow_credentials=True,
    allow_methods="GET,POST,PUT,DELETE",
    allow_headers="*",
)

# Mount static files
static_dir = os.path.join(os.getcwd(), settings.static_dir)
if os.path.exists(static_dir):
    app.mount("/static", StaticFiles(directory=static_dir), name="static")

# Include routers
app.include_router(ai_router)
app.include_router(proxy_router)

@app.get("/health")
async def health_check():
    """
    Application health check
    """
    return {
        "status": "healthy",
        "service": "EPICS Archiver Appliance SVG Viewer",
        "version": "2.0.0"
    }


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.reload,
        log_level=settings.log_level.lower()
    )
