"""
Jira service for handling Jira API operations.
"""

import logging
from typing import Any, Dict, List, Optional

from http_client import APIClient
from jira_utils import extract_description_from_jira, extract_field_value, format_issue_output

logger = logging.getLogger(__name__)

class JiraService:
    """Service class for Jira operations."""
   
    def __init__(self, api_client: APIClient):
        self.api_client = api_client
   
    async def get_issue_details(self, issue_key: str) -> Optional[Dict[str, Any]]:
        """
        Fetch comprehensive details for a Jira issue.
       
        Args:
            issue_key: Jira issue key (e.g., PROJ-123)
           
        Returns:
            Dictionary containing issue details or None if failed
        """
        data = await self.api_client.make_jira_request(f"/rest/api/3/issue/{issue_key}")
        if not data:
            return None
       
        fields = data.get("fields", {})
       
        return {
            "key": issue_key,
            "summary": fields.get("summary", "No summary"),
            "status": extract_field_value(fields.get("status"), "name"),
            "reporter": extract_field_value(fields.get("reporter"), "displayName"),
            "assignee": extract_field_value(fields.get("assignee"), "displayName"),
            "priority": extract_field_value(fields.get("priority"), "name"),
            "issue_type": extract_field_value(fields.get("issuetype"), "name"),
            "description": extract_description_from_jira(fields.get("description")),
            "subtasks": fields.get("subtasks", [])
        }
   
    async def get_subtask_details(self, subtask_data: Dict[str, Any]) -> Dict[str, str]:
        """
        Fetch details for a Jira subtask.
       
        Args:
            subtask_data: Subtask information from parent issue
           
        Returns:
            Dictionary containing subtask details
        """
        sub_key = subtask_data.get("key")
        if not sub_key:
            return {"error": "No subtask key found"}
       
        sub_data = await self.api_client.make_jira_request(f"/rest/api/3/issue/{sub_key}")
        if not sub_data:
            return {"key": sub_key, "error": "Unable to fetch subtask details"}
       
        sub_fields = sub_data.get("fields", {})
       
        return {
            "key": sub_key,
            "summary": sub_fields.get("summary", "No summary"),
            "status": extract_field_value(sub_fields.get("status"), "name"),
            "reporter": extract_field_value(sub_fields.get("reporter"), "displayName"),
            "description": extract_description_from_jira(sub_fields.get("description"))
        }
   
    async def get_full_issue_with_subtasks(self, issue_key: str) -> str:
        """
        Get a formatted string with full issue details including subtasks.
       
        Args:
            issue_key: Jira issue key (e.g., PROJ-123)
           
        Returns:
            Formatted string containing issue and subtask details
        """
        logger.info(f"Fetching full issue details for {issue_key}")
       
        # Fetch main issue details
        issue_details = await self.get_issue_details(issue_key)
        if not issue_details:
            return f"Unable to fetch Jira ticket {issue_key}."
       
        # Fetch subtask details
        subtask_details = []
        for subtask_data in issue_details.get("subtasks", []):
            subtask_info = await self.get_subtask_details(subtask_data)
            subtask_details.append(subtask_info)
       # Format and return results
        return format_issue_output(issue_details, subtask_details)