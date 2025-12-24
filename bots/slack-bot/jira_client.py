"""JIRA Integration Client for Smart Document Slack Bot.

This module provides functionality to create and manage JIRA tickets from the Slack bot.
It handles the connection to JIRA and provides both synchronous and asynchronous methods
for ticket creation.

Environment Variables Required:
    - JIRA_SERVER: URL of the JIRA instance
    - JIRA_USER: Username for JIRA authentication
    - JIRA_API_TOKEN: API token for JIRA authentication
    - JIRA_PROJECT: Key of the JIRA project where tickets will be created

Dependencies:
    - jira: Python JIRA library for JIRA REST API integration
    - asyncio: For asynchronous operations
    - os: For environment variable access
"""

from jira import JIRA
import os
import asyncio

if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv(override=True)
    
JIRA_SERVER = str(os.environ.get("JIRA_SERVER"))
JIRA_USER = str(os.environ.get("JIRA_USER"))
JIRA_API_TOKEN = str(os.environ.get("JIRA_API_TOKEN"))
JIRA_PROJECT = str(os.environ.get("JIRA_PROJECT"))
jira = JIRA(server=JIRA_SERVER, basic_auth=(JIRA_USER, JIRA_API_TOKEN))

def get_JIRA_user_details(user_name: str, email: str) -> str:
    users = jira.search_users(query=email)
    if users:
        return f"[~accountid:{users[0].accountId}]"
    else:
        return f"{user_name} {email}"

def create_jira_ticket(summary: str, description: str) -> tuple[str, str]:
    """Create a new JIRA ticket with the specified details.

    Creates a bug ticket in the configured JIRA project with the provided summary
    and description. The ticket is automatically labeled with 'slack-smart-document-bot'.

    Args:
        summary: The title/summary of the JIRA ticket
        description: Detailed description of the issue, supports JIRA markdown

    Returns:
        tuple: A tuple containing:
            - str: The key of the created JIRA ticket (e.g., "PROJ-123")
            - str: The full URL to the created ticket

    Example:
        >>> key, url = create_jira_ticket("Bot Error", "Error in response generation")
        >>> print(f"Created ticket {key} at {url}")
    """
    # Define ticket details
    issue_dict = {
        "project": {"key": JIRA_PROJECT},
        "summary": summary,
        "description": description,
        "issuetype": {"name": "Bug"},
        "labels": ["slack-smart-document-bot"]
    }
    new_issue = jira.create_issue(fields=issue_dict)
    return new_issue.key, f"{JIRA_SERVER}/browse/{new_issue.key}"

async def async_create_ticket(summary: str, description: str) -> str:
    """Asynchronously create a JIRA ticket.

    This is an async wrapper around create_jira_ticket that runs the synchronous
    JIRA API calls in a separate thread to avoid blocking the event loop.

    Args:
        summary: The title/summary of the JIRA ticket
        description: Detailed description of the issue

    Returns:
        str: The key of the created JIRA ticket (e.g., "PROJ-123")

    Example:
        >>> issue_key = await async_create_ticket("Test Issue", "Test Description")
        >>> print(f"Created ticket: {issue_key}")
    """
    issue, link = await asyncio.to_thread(create_jira_ticket, summary, description)
    print(f"JIRA Ticket Created: {issue}")
    return issue

if __name__ == "__main__":
    asyncio.run(async_create_ticket("Test Ticket", "This is a test description"))