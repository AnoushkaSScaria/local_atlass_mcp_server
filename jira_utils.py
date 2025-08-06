"""
Utility functions for working with Jira data.
"""

import logging
from typing import Any, Dict, Optional

logger = logging.getLogger(__name__)

def extract_description_from_jira(description_field: Optional[Dict[str, Any]]) -> str:
    """
    Safely extract description text from Jira's complex description structure.
   
    Args:
        description_field: Jira description field data
       
    Returns:
        Extracted text or default message if no description available
    """
    if not description_field:
        return "No description available"
   
    try:
        content = description_field.get("content", [])
        if not content:
            return "No description available"
       
        # Extract text from nested content structure
        text_parts = []
        for item in content:
            if item.get("type") == "paragraph":
                paragraph_content = item.get("content", [])
                for text_item in paragraph_content:
                    if text_item.get("type") == "text":
                        text = text_item.get("text", "")
                        if text:
                            text_parts.append(text)
       
        return " ".join(text_parts) if text_parts else "No description available"
       
    except (AttributeError, KeyError, TypeError) as e:
        logger.warning(f"Error extracting description: {e}")
        return "No description available"

def extract_field_value(field_data: Optional[Dict[str, Any]], field_name: str) -> str:
    """
    Safely extract a field value from Jira field data.
   
    Args:
        field_data: Dictionary containing field information
        field_name: Name of the field to extract
       
    Returns:
        Field value or "Unknown" if not available
    """
    if not field_data:
        return "Unknown"
   
    if isinstance(field_data, dict):
        return field_data.get(field_name, "Unknown")
   
    return str(field_data) if field_data else "Unknown"

def format_issue_output(issue_details: Dict[str, Any], subtask_details: list) -> str:
    """
    Format Jira issue and subtask information for output.
   
    Args:
        issue_details: Main issue details
        subtask_details: List of subtask details
       
    Returns:
        Formatted string representation
    """
    result = f"""
Jira Ticket: {issue_details['key']}
Summary: {issue_details['summary']}
Status: {issue_details['status']}
Reporter: {issue_details['reporter']}
Description: {issue_details['description']}
"""
   
    if subtask_details:
        result += "\nChild Stories/Subtasks:\n"
        for subtask in subtask_details:
            if "error" in subtask:
                result += f"\n  - {subtask.get('key', 'Unknown')}: {subtask['error']}\n"
            else:
                result += f"""
  - {subtask['key']}: {subtask['summary']}
    Status: {subtask['status']}
    Reporter: {subtask['reporter']}
    Description: {subtask['description']}
"""
    else:
        result += "\nNo child stories or subtasks found.\n"
   
    return result