"""
MCP Server for Jira and Confluence Integration

This FastMCP server provides tools for interacting with Jira and Confluence APIs.
It supports fetching Jira tickets, creating Confluence pages, and generating
test plans from Jira issues.

Key Features:
- Fetch Jira tickets with child stories/subtasks
- Create and update Confluence pages
- Generate test plans from Jira data
- Robust error handling and logging
- Environment variable configuration
- Modular, deployment-ready structure

Usage:
    python server.py

Environment Variables Required:
    - JIRA_EMAIL: Your Atlassian account email
    - ATLASSIAN_API_TOKEN: Your Atlassian API token
"""

import sys
import io
import logging

from mcp.server.fastmcp import FastMCP

# Local imports
from config import config
from http_client import APIClient
from jira_service import JiraService
from confluence_service import ConfluenceService

# ============================================================================
# LOGGING AND SYSTEM CONFIGURATION
# ============================================================================

# Configure stdout/stderr encoding for proper Unicode handling
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# ============================================================================
# MCP SERVER SETUP
# ============================================================================

# Initialize FastMCP server
mcp = FastMCP("jira-confluence")

# Initialize services
api_client = APIClient()
jira_service = JiraService(api_client)
confluence_service = ConfluenceService(api_client)

# ============================================================================
# MCP TOOLS
# ============================================================================
@mcp.tool(
    name="get_jira_ticket",
    description="Get details for a Jira ticket by issue key, including child stories and subtasks"
)
async def get_jira_ticket(issue_key: str) -> str:
    """
    Fetch comprehensive details for a Jira ticket.
   
    Args:
        issue_key: Jira issue key (e.g., PROJ-123)
       
    Returns:
        Formatted string containing issue and subtask details
    """
    return await jira_service.get_full_issue_with_subtasks(issue_key)

@mcp.tool(
    name="create_confluence_page",
    description="Create a new page in Confluence with specified content"
)
async def create_confluence_page(space_key: str, title: str, body: str) -> str:
    """
    Create a page in Confluence with the given space key, title, and body content.
   
    Args:
        space_key: Confluence space key where the page will be created
        title: Title for the new page
        body: HTML content for the page body
       
    Returns:
        Success message with page URL or error description
    """
    logger.info(f"Creating Confluence page '{title}' in space '{space_key}'")
   
    try:
        # Validate inputs
        if not all([space_key, title, body]):
            return "Error: space_key, title, and body are all required"
       
        # Create the page
        response_data = await confluence_service.create_page(space_key, title, body)
       
        if response_data:
            page_url = confluence_service.extract_page_url(response_data)
            return f"Page created successfully: {page_url}"
        else:
            return "Failed to create page: API request failed"
           
    except Exception as e:
        logger.error(f"Error creating page: {e}")
        return f"Error creating page: {str(e)}"

@mcp.tool(
    name="create_test_plan_from_jira",
    description="Create or update a Confluence page with a test plan based on Jira ticket data"
)
async def create_test_plan_from_jira(
    issue_key: str,
    confluence_space_key: str,
    confluence_title: str,
    test_plan: str
) -> str:
    """
    Create or update a Confluence page with a provided test plan.
   
    Args:
        issue_key: Jira issue key for reference and validation
        confluence_space_key: Confluence space where the page should be created
        confluence_title: Title for the Confluence page
        test_plan: Complete test plan content in HTML format
       
    Returns:
        Success message with page URL or error description
    """
    logger.info(f"Creating test plan for {issue_key} in Confluence")
   
    try:
        # Validate inputs
        if not all([issue_key, confluence_space_key, confluence_title, test_plan]):
            return "Error: All parameters are required"
       
        # Fetch Jira ticket for validation and logging
        issue_details = await jira_service.get_issue_details(issue_key)
        if not issue_details:
            return f"Unable to fetch Jira ticket {issue_key} for validation."
       
        logger.info(f"Validated Jira ticket - Summary: {issue_details['summary']}")
       
        # Create or update the page
        response_data, was_updated = await confluence_service.create_or_update_page(
            confluence_space_key, confluence_title, test_plan
        )
       
        if response_data:
            page_url = confluence_service.extract_page_url(response_data)
            action = "updated" if was_updated else "created"
            return f"Test plan page {action} successfully: {page_url}"
        else:
            action = "update" if was_updated else "create"
            return f"Failed to {action} test plan page"
               
    except Exception as e:
        logger.error(f"Exception in create_test_plan_from_jira: {e}")
        return f"Error creating or updating test plan page: {str(e)}"

# ============================================================================
# SERVER ENTRY POINT
# ============================================================================

def main():
    """
    Main entry point for the MCP server.
   
    Validates configuration and starts the server with stdio transport.
    """
    logger.info("Starting Jira-Confluence MCP Server...")
   
    # Validate configuration
    if not config.validate():
        logger.error("Configuration validation failed. Exiting.")
        sys.exit(1)
   
    logger.info("Configuration validated successfully")
    logger.info("Available tools:")
    logger.info("  - get_jira_ticket: Fetch Jira issue details")
    logger.info("  - create_confluence_page: Create new Confluence pages")
    logger.info("  - create_test_plan_from_jira: Create/update test plan pages")
   
    # Start the server with stdio transport
    mcp.run(transport='stdio')

if __name__ == "__main__":
    main()