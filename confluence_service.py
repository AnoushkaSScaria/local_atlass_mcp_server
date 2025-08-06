"""
Confluence service for handling Confluence API operations.
"""

import logging
from typing import Any, Dict, Optional

from http_client import APIClient

logger = logging.getLogger(__name__)

class ConfluenceService:
    """Service class for Confluence operations."""
   
    def __init__(self, api_client: APIClient):
        self.api_client = api_client
   
    async def find_existing_page(self, space_key: str, title: str) -> Optional[Dict[str, Any]]:
        """
        Search for an existing Confluence page by title and space.
       
        Args:
            space_key: Confluence space key
            title: Page title to search for
           
        Returns:
            Page information if found, None otherwise
        """
        search_params = {
            "title": title,
            "spaceKey": space_key,
            "expand": "version"
        }
       
        search_data = await self.api_client.make_confluence_request(
            "/rest/api/content", search_params, "GET"
        )
       
        if search_data and search_data.get("results"):
            return search_data["results"][0]
       
        return None
   
    async def create_page(self, space_key: str, title: str, content: str) -> Optional[Dict[str, Any]]:
        """
        Create a new Confluence page.
       
        Args:
            space_key: Confluence space key
            title: Page title
            content: Page content in storage format
           
        Returns:
            API response data or None if failed
        """
        page_data = {
            "type": "page",
            "title": title,
            "space": {"key": space_key},
            "body": {
                "storage": {
                    "value": content,
                    "representation": "storage"
                }
            }
        }
       
        return await self.api_client.make_confluence_request("/rest/api/content/", page_data, "POST")
   
    async def update_page(
        self,
        page_id: str,
        space_key: str,
        title: str,
        content: str,
        current_version: int
    ) -> Optional[Dict[str, Any]]:
        """
        Update an existing Confluence page.
       
        Args:
            page_id: ID of the page to update
            space_key: Confluence space key
            title: Page title
            content: New page content
            current_version: Current version number of the page
           
        Returns:
            API response data or None if failed
        """
        update_data = {
            "id": page_id,
            "type": "page",
            "title": title,
            "space": {"key": space_key},
            "body": {
                "storage": {
                    "value": content,
                    "representation": "storage"
                }
            },
            "version": {
                "number": current_version + 1
            }
        }
       
        return await self.api_client.make_confluence_request(
            f"/rest/api/content/{page_id}", update_data, "PUT"
        )
   
    def extract_page_url(self, response_data: Dict[str, Any]) -> str:
        """
        Extract the web URL from Confluence API response.
       
        Args:
            response_data: API response containing page information
           
        Returns:
            Full URL to the created/updated page
        """
        links = response_data.get('_links', {})
        base_url = links.get('base', '')
        web_ui = links.get('webui', '')
        return f"{base_url}{web_ui}"
   
    async def create_or_update_page(
        self,
        space_key: str,
        title: str,
        content: str
    ) -> tuple[Optional[Dict[str, Any]], bool]:
        """
        Create a new page or update an existing one.
       
        Args:
            space_key: Confluence space key
            title: Page title
            content: Page content in storage format
           
        Returns:
            Tuple of (response_data, was_updated)
        """
        # Check if page already exists
        existing_page = await self.find_existing_page(space_key, title)
       
        if existing_page:
            # Update existing page
            page_id = existing_page["id"]
            current_version = existing_page["version"]["number"]
           
            logger.info(f"Updating existing page {page_id}, version {current_version}")
           
            response_data = await self.update_page(
                page_id, space_key, title, content, current_version
            )
           
            return response_data, True
        else:
            # Create new page
            logger.info("Creating new page")
           
            response_data = await self.create_page(space_key, title, content)
           
            return response_data, False