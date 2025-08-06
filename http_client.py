"""
HTTP client utilities for making API requests.
"""

import logging
from typing import Any, Dict, Optional

import httpx
from config import config
from auth import get_jira_headers, get_confluence_headers

logger = logging.getLogger(__name__)

class APIClient:
    """HTTP client for making API requests to Jira and Confluence."""
   
    def __init__(self, timeout: float = None):
        self.timeout = timeout or config.request_timeout
   
    async def make_jira_request(self, endpoint: str) -> Optional[Dict[str, Any]]:
        """
        Make an authenticated GET request to the Jira API.
       
        Args:
            endpoint: API endpoint path (starting with /)
           
        Returns:
            JSON response data or None if request failed
        """
        url = config.get_jira_url(endpoint)
        headers = get_jira_headers()
       
        async with httpx.AsyncClient() as client:
            try:
                logger.info(f"Making Jira request to {endpoint}")
                response = await client.get(url, headers=headers, timeout=self.timeout)
                response.raise_for_status()
               
                return response.json()
               
            except httpx.HTTPStatusError as e:
                logger.error(f"HTTP error making Jira request: {e.response.status_code} - {e.response.text}")
                return None
            except Exception as e:
                logger.error(f"Error making Jira request: {e}")
                return None
   
    async def make_confluence_request(
        self,
        endpoint: str,
        payload: Dict[str, Any],
        method: str = "POST"
    ) -> Optional[Dict[str, Any]]:
        """
        Make an authenticated request to the Confluence API.
       
        Args:
            endpoint: API endpoint path (starting with /)
            payload: JSON payload for the request
            method: HTTP method (POST, PUT, GET)
           
        Returns:
            JSON response data or None if request failed
        """
        url = config.get_confluence_url(endpoint)
        headers = get_confluence_headers()
       
        async with httpx.AsyncClient() as client:
            try:
                logger.info(f"Making Confluence {method} request to {endpoint}")
               
                if method.upper() == "POST":
                    response = await client.post(url, headers=headers, json=payload, timeout=self.timeout)
                elif method.upper() == "PUT":
                    response = await client.put(url, headers=headers, json=payload, timeout=self.timeout)
                elif method.upper() == "GET":
                    response = await client.get(url, headers=headers, params=payload, timeout=self.timeout)
                else:
                    raise ValueError(f"Unsupported HTTP method: {method}")
               
                response.raise_for_status()
                return response.json()
               
            except httpx.HTTPStatusError as e:
                logger.error(f"HTTP error making Confluence request: {e.response.status_code} - {e.response.text}")
                return None
            except Exception as e:
                logger.error(f"Error making Confluence request: {e}")
                return None