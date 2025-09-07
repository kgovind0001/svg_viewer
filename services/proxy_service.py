"""
Proxy Service for forwarding requests to the EPICS Archiver Appliance
"""

import logging
from typing import Optional
import httpx
from fastapi import HTTPException

from core.config import settings

logger = logging.getLogger(__name__)


class ProxyService:
    """
    Service for proxying requests to the EPICS Archiver Appliance
    """
    
    def __init__(self):
        self.retrieval_url = settings.retrieval_url.rstrip('/')
        self.client = httpx.AsyncClient(timeout=30.0)
    
    async def proxy_request(self, path: str) -> tuple[bytes, dict, int]:
        """
        Proxy a request to the Archiver Appliance
        
        Args:
            path: The path to proxy (without /retrieval prefix)
            
        Returns:
            tuple: (content, headers, status_code)
        """
        proxied_url = f"{self.retrieval_url}{path}"
        
        logger.info(f"Proxying request to: {proxied_url}")
        
        try:
            async with self.client.stream('GET', proxied_url) as response:
                # Read the response content
                content = b""
                async for chunk in response.aiter_bytes():
                    content += chunk
                
                # Extract headers (excluding hop-by-hop headers)
                headers = {}
                for name, value in response.headers.items():
                    if name.lower() not in [
                        'connection', 'keep-alive', 'proxy-authenticate',
                        'proxy-authorization', 'te', 'trailers', 'transfer-encoding', 'upgrade'
                    ]:
                        headers[name] = value
                
                return content, headers, response.status_code
                
        except httpx.TimeoutException:
            logger.error(f"Timeout while proxying to {proxied_url}")
            raise HTTPException(status_code=504, detail="Gateway timeout")
        except httpx.HTTPStatusError as e:
            logger.error(f"HTTP error from retrieval URL: {e}")
            raise HTTPException(status_code=e.response.status_code, detail=f"HTTP error from retrieval URL: {e}")
        except httpx.RequestError as e:
            logger.error(f"Failed to reach retrieval URL: {e}")
            raise HTTPException(status_code=502, detail=f"Failed to reach retrieval URL: {e}")
        except Exception as e:
            logger.error(f"Unexpected error while proxying: {e}")
            raise HTTPException(status_code=500, detail=f"Unexpected error: {e}")
    
    async def close(self):
        """Close the HTTP client"""
        await self.client.aclose()
