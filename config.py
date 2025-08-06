"""
Configuration management for the MCP server.
"""

import os
import logging
from typing import Optional

logger = logging.getLogger(__name__)

class Config:
    """Configuration class for the MCP server."""
   
    def __init__(self):
        self.jira_base_url = "https://onedatascan.atlassian.net"
        self.confluence_base_url = "https://onedatascan.atlassian.net/wiki"
       
        # Load from environment variables
        self.jira_email = os.getenv("JIRA_EMAIL")
        self.jira_api_token = os.getenv("JIRA_API_TOKEN")
        self.confluence_api_token = os.getenv("CONFLUENCE_API_TOKEN")

       
        # Default headers for API requests
        self.default_headers = {
            "Accept": "application/json",
            "Content-Type": "application/json"
        }
       
        # HTTP timeout settings
        self.request_timeout = 30.0
   
    def validate(self) -> bool:
        """Validate that all required configuration is present."""
        missing = []
        if not self.jira_email:
            missing.append("JIRA_EMAIL")
        if not self.jira_api_token:
            missing.append("JIRA_API_TOKEN")
        if not self.confluence_api_token:
            missing.append("CONFLUENCE_API_TOKEN")

        if missing:
            logger.error(f"Missing required environment variables: {', '.join(missing)}")
            return False
       
        logger.info("Configuration validation successful")
        return True
   
    def get_jira_url(self, endpoint: str) -> str:
        """Get full Jira API URL for an endpoint."""
        return f"{self.jira_base_url}{endpoint}"
   
    def get_confluence_url(self, endpoint: str) -> str:
        """Get full Confluence API URL for an endpoint."""
        return f"{self.confluence_base_url}{endpoint}"

# Global configuration instance
config = Config()