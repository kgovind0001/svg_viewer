"""
Proxy routes for forwarding requests to EPICS Archiver Appliance
"""

import logging
from fastapi import APIRouter, Request, HTTPException, Depends
from fastapi.responses import Response
from starlette.responses import FileResponse
import os

from services.proxy_service import ProxyService

logger = logging.getLogger(__name__)

router = APIRouter(tags=["Proxy"])

# Dependency to get proxy service instance
def get_proxy_service() -> ProxyService:
    return ProxyService()


@router.get("/retrieval/ui/viewer/{file_path:path}")
async def serve_viewer_file(file_path: str):
    """
    Serve local viewer files from static directory
    """
    from core.config import settings
    
    # Get the current working directory (project root)
    current_dir = os.getcwd()
    static_dir = os.path.join(current_dir, settings.static_dir)
    full_path = os.path.join(static_dir, file_path)
    
    # Security check: ensure the file is within the static directory
    if not os.path.abspath(full_path).startswith(os.path.abspath(static_dir)):
        raise HTTPException(status_code=403, detail="Access denied")
    
    if os.path.isfile(full_path):
        return FileResponse(full_path)
    else:
        raise HTTPException(status_code=404, detail="File not found")


@router.get("/retrieval/data/{path:path}")
async def proxy_data_request(
    path: str,
    request: Request,
    proxy_service: ProxyService = Depends(get_proxy_service)
):
    """
    Proxy data requests to Archiver Appliance
    """
    # Reconstruct the full path with query parameters
    full_path = f"/data/{path}"
    if request.query_params:
        query_string = str(request.query_params)
        full_path += f"?{query_string}"
    
    try:
        content, headers, status_code = await proxy_service.proxy_request(full_path)
        
        return Response(
            content=content,
            status_code=status_code,
            headers=headers
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error in proxy: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/retrieval/bpl/{path:path}")
async def proxy_bpl_request(
    path: str,
    request: Request,
    proxy_service: ProxyService = Depends(get_proxy_service)
):
    """
    Proxy BPL requests to Archiver Appliance
    """
    # Reconstruct the full path with query parameters
    full_path = f"/bpl/{path}"
    if request.query_params:
        query_string = str(request.query_params)
        full_path += f"?{query_string}"
    
    try:
        content, headers, status_code = await proxy_service.proxy_request(full_path)
        
        return Response(
            content=content,
            status_code=status_code,
            headers=headers
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error in proxy: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")
