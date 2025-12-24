"""Slack Interactivity Handler for Smart Document Slack Bot.

This module handles all interactive components from Slack, including:
- Modal submissions
- Button clicks
- Error reporting functionality

The module processes user interactions and creates JIRA tickets for reported errors,
maintaining a connection between Slack threads and JIRA issues for tracking purposes.

Dependencies:
    - fastapi: For handling HTTP requests
    - slack_client: For Slack API interactions
    - jira_client: For creating JIRA tickets
"""

from fastapi import FastAPI, Request, Form
from fastapi.responses import JSONResponse
import json
import asyncio
from typing import Any, Dict
from slack_bot_setup import slack_client, BOT_ID
from jira_client import create_jira_ticket, get_JIRA_user_details
from logger_config import get_logger
from llm_assistant import get_openai_messages
from utils import convert_markdown_to_slack
# Initialize logger
logger = get_logger("interactivity_handler")

async def handle_slack_interactivity(request: Request) -> None:
    """Process incoming Slack interactive component payloads.

    This function serves as the main entry point for all Slack interactivity,
    routing different types of interactions to their appropriate handlers.

    Args:
        request: FastAPI Request object containing the Slack payload

    Supported Interactions:
        - block_actions: Button clicks and other block kit interactions
        - view_submission: Modal form submissions
    """
    logger.info("Received Slack interactivity request")
    form_data = await request.form()
    payload_str = form_data.get("payload", "{}")
    if not isinstance(payload_str, str):
        payload_str = str(payload_str)
    payload: Dict[str, Any] = json.loads(payload_str)
    
    event_type = payload.get("type")
    logger.debug("Processing interactivity event type: %s", event_type)
    
    if event_type == "block_actions":
        action = payload.get("actions", [])[0]
        action_id = action.get("action_id")
        logger.debug("Processing block action: %s", action_id)
        if action_id == "report_error":
            report_error(payload, action)
    elif event_type == "view_submission":
        logger.debug("Processing view submission")
        await handle_modal_submission(payload)
    else:
        logger.debug("Unhandled event type: %s", event_type)
        pass

def report_error(payload: dict, action: dict) -> None:
    """Open a modal dialog for users to report errors in bot responses.

    Creates and displays a modal form where users can provide details about
    errors they've encountered in the bot's responses.

    Args:
        payload: The full Slack interaction payload
        action: The specific action data from the interaction

    The modal includes:
        - A text input field for error description
        - Context data about the original message stored in private_metadata
    """
    logger.info("Opening error report modal")
    # Extract question and answer from the button value
    context_data = json.loads(action.get("value")) # type: ignore
    openai_response = context_data.get("openai_response")
    channel_id = context_data.get("channel_id")
    thread_ts = context_data.get("thread_ts")
    message_ts = context_data.get("message_ts")
    
    logger.debug("Error report context - Channel: %s, Thread: %s", channel_id, thread_ts)
    
    slack_client.views_open(
        trigger_id=payload.get("trigger_id"),
        view={
            "type": "modal",
            "callback_id": "error_report",
            "private_metadata": json.dumps({"openai_response": openai_response, "channel_id": channel_id, "thread_ts": thread_ts, "message_ts": message_ts}),
            "title": {"type": "plain_text", "text": "Report an Error"},
            "blocks": [
                    {
                        "type": "input",
                        "block_id": "error_comment",
                        "label": {"type": "plain_text", "text": "Please describe the error"},
                        "element": {
                            "type": "plain_text_input",
                            "action_id": "comment_input",
                            "multiline": True
                        }
                    }
            ],
            "submit": {"type": "plain_text", "text": "Submit"}
        }
    )
    logger.debug("Error report modal opened successfully")


async def handle_modal_submission(payload: dict) -> None:
    """Process the submission of an error report modal.

    Creates a JIRA ticket based on the user's error report and updates the
    original Slack message with the ticket information.

    Args:
        payload: Dict containing the modal submission data and user information

    The function:
        1. Extracts error details and context from the modal
        2. Gets the reporting user's information
        3. Creates a JIRA ticket with the error details
        4. Updates the original Slack message with the ticket reference
    """
    try:
        logger.info("Processing error report modal submission")
        # Extract metadata from modal submission
        view = payload.get("view", {})
        metadata = json.loads(view.get("private_metadata", "{}"))
        openai_response = metadata.get("openai_response")

        question, answer = await get_openai_messages(openai_response)
        answer = convert_markdown_to_slack(answer)
        tokens_used_str = f"_*Tokens used:* {'{:,}'.format(openai_response.get("tokens_used"))}_" # type: ignore
        channel_id = metadata.get("channel_id")
        thread_ts = metadata.get("thread_ts") 
        message_ts = metadata.get("message_ts")
        error_comment = view["state"]["values"]["error_comment"]["comment_input"]["value"]

        logger.debug("Modal submission metadata - Channel: %s, Thread: %s", channel_id, thread_ts)

        # Get channel details
        channel_name, channel_details = get_channel_details(channel_id, thread_ts, message_ts)
        logger.debug("Retrieved channel details - Name: %s", channel_name)

        # Get user details
        user_name, user_email, user_jira_details = get_user_details(payload)
        logger.debug("Retrieved user details - Name: %s, Email: %s", user_name, user_email)

        # Create JIRA ticket
        jira_description = (
            f"*Reported by:* {user_jira_details} in Slack ({channel_details})\n\n"
            f"*Defect:*\n{error_comment}\n\n"
            f"*User Question:*\n{question}\n\n"
            f"*Assistant Answer:*\n{answer}\n\n"
            f"{tokens_used_str}"
        )
        
        logger.info("Creating JIRA ticket for error report")
        jira_issue_key, jira_link = create_jira_ticket(error_comment, jira_description)
        logger.info("Created JIRA ticket: %s", jira_issue_key)

        # Update Slack message
        slack_message = (
            f"*Question:*\n{question}\n\n"
            f"*Answer:*\n{answer}\n\n"
            f"{tokens_used_str}\n\n"
            f"⚠️ *Error Reported by @{user_name}:*\n{error_comment}\n\n"
            f"<{jira_link}|JIRA Ticket: {jira_issue_key}>"
        )

        logger.debug("Updating Slack message with JIRA ticket reference")
        slack_client.chat_update(
            channel=channel_id,
            ts=message_ts,
            text=slack_message,
            thread_ts=thread_ts
        )
        logger.info("Successfully processed error report and created JIRA ticket")
    except Exception as e:
        logger.error(f"Error handling modal submission: {str(e)}")
        raise

# Get channel details
def get_channel_details(channel_id: str, thread_ts: str, message_ts: str) -> tuple[str, str]:
    logger.debug("Fetching channel details for channel: %s", channel_id)
    response = slack_client.team_info()
    slack_workspace = response["team"]["domain"]

    channel_info = slack_client.conversations_info(channel=channel_id)
    if channel_info["channel"]["is_im"]:
        logger.debug("Channel is a direct message")
        return "IM", "IM"
    else:
        slack_channel_url = f"https://{slack_workspace}.slack.com/archives/{channel_id}"
        message_ts_str = message_ts.replace(".", "")
        thread_ts_str = thread_ts.replace(".", "")
        thread_first_message_ts = int(thread_ts_str) + 1 # Makes the thread panel on the side
        thread_url = f"https://{slack_workspace}.slack.com/archives/{channel_id}/p{thread_first_message_ts}?thread_ts={thread_ts}"
        message_url = f"https://{slack_workspace}.slack.com/archives/{channel_id}/p{message_ts_str}?thread_ts={thread_ts}"
        channel_name = channel_info["channel"].get("name", "Unknown")
        channel_details = f"[#{channel_name}| {slack_channel_url}], [thread| {thread_url}], [message| {message_url}]"
        logger.debug("Retrieved channel details for #%s", channel_name)
        return channel_name, channel_details

# Get user details
def get_user_details(payload: dict) -> tuple[str, str, str]:
    user_id = payload.get("user", {}).get("id")
    logger.debug("Fetching user details for user ID: %s", user_id)
    user_info = slack_client.users_info(user=user_id)
    user_name = user_info["user"]["real_name"]
    user_email = user_info["user"]["profile"]["email"]
    user_jira = get_JIRA_user_details(user_name, user_email)
    logger.debug("Retrieved user details - Name: %s", user_name)
    return user_name, user_email, user_jira