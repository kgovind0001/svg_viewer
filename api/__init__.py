"""
API module for the EPICS Archiver Appliance SVG Viewer
"""

from api.ai_routes import router as ai_router
from api.proxy_routes import router as proxy_router

__all__ = ["ai_router", "proxy_router"]
