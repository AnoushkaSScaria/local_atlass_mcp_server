"""
Authentication utilities for Atlassian APIs.
"""

import base64
from typing import Dict
from config import config

def create_auth_headers(token: str, email: str) -> Dict[str, str]:
    """
    Create authentication headers for Atlassian API requests.
   
    Uses Basic Authentication with base64 encoded email:token combination.
   
    Args:
        token: API token for the service
        email: User email address
       
    Returns:
        Dictionary containing headers with Authorization
    """
    auth_string = f"{email}:{token}"
    b64_auth = base64.b64encode(auth_string.encode()).decode()
   
    return {
        **config.default_headers,
        "Authorization": f"Basic {b64_auth}"
    }

def get_jira_headers() -> Dict[str, str]:
    """Get authentication headers for Jira API requests."""
    return create_auth_headers(config.jira_api_token, config.jira_email)

def get_confluence_headers() -> Dict[str, str]:
    """Get authentication headers for Confluence API requests."""
    return create_auth_headers(config.confluence_api_token, config.jira_email)