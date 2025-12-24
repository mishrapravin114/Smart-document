from slack_sdk import WebClient
from slack_sdk.errors import SlackApiError
import re
import asyncio
from colorama import Fore, Style
from logger_config import get_logger
from llm_assistant import send_message_to_assistant_openai 
from typing import Optional, Dict, Any, List
from utils import convert_markdown_to_slack, in_progress_message, in_progress_message, extract_file_urls
from utils import get_warning_message
from slack_blocks import response_block
from slack_bot_setup import slack_client, BOT_ID, slack_token
# Initialize logger
logger = get_logger("events")




async def handle_message_event(event: Dict[str, Any]) -> Dict[str, str]:
    """Handle incoming message events from Slack.

    Args:
        event: Slack event data dictionary
    Returns:
        Dict with status response
    """


    try:
        # Safely get event data with defaults
        message_text = event.get("text", "")
        channel_type = event.get("channel_type", "")
        channel_id = event.get("channel", "")
        user_id = event.get("user", "")
        thread_ts = event.get("thread_ts") or event["ts"]  # Ensure response is in thread

        # Skip slash commands
        if message_text.startswith('/'):
            logger.info("Skipping slash command: %s", message_text)
            return {"status": "ok"}

        # In channels, only respond if tagged
        if channel_type in ["channel", "group"] and f"<@{BOT_ID}>" not in message_text:
            logger.debug("Skipping message: %s", message_text)
            return {"status": "ok"}

        # Extract both document files and images from the message
        file_paths, image_paths = extract_file_urls(event, str(slack_token))
        total_files = len(event.get("files", []))
        
        if total_files > 0:
            logger.info(f"Found {total_files} files: {len(file_paths)} documents, {len(image_paths)} images")

        # Send appropriate progress message
       
        progress_message = slack_client.chat_postMessage(
            channel=channel_id,
            text=in_progress_message(user_id, channel_id) + get_warning_message(thread_ts),
            thread_ts=thread_ts
        )
        
        # Remove all Slack mentions from the message text
        # Slack mentions are in the format <@USER_ID>
        question_text = re.sub(r'<@[A-Z0-9]+>', '', message_text).strip()
        logger.debug(f"Message after removing mentions: {question_text}")
        # Pass text, files, and images to assistant
        response_text, openai_response = await send_message_to_assistant_openai(
            thread_ts=thread_ts,
            user_message=question_text, 
            file_paths=file_paths,
            image_paths=image_paths
        )
        
        # Update with response
        response_text = convert_markdown_to_slack(response_text) + get_warning_message(thread_ts)
        fallback_text, blocks = response_block(question_text, response_text, channel_id, thread_ts, progress_message["ts"], openai_response)
        slack_client.chat_update(
            channel=channel_id,
            ts=progress_message["ts"],
            text=fallback_text,
            blocks=blocks,
            thread_ts=thread_ts
        )

    except SlackApiError as e:
        logger.error("Error posting message: %s", e.response['error'])
    except Exception as e:
        logger.error("Unexpected error: %s", str(e))

    return {"status": "ok"}


async def handle_slack_events(data: Dict[str, Any]) -> Dict[str, str]:
    """Handle incoming Slack events.

    Args:
        data: Slack event data dictionary
    Returns:
        Dict with response for Slack
    """
    # Handle URL verification challenge
    if data and data.get("type") == "url_verification":
        logger.info(f"{Fore.YELLOW}Responding to challenge{Style.RESET_ALL}")
        return {"challenge": data.get("challenge", "")}

    # Handle other events
    event = data.get("event", {}) if data else {}
    if not event:
        return {"status": "ok"}

    logger.debug(f"Handling event: {event}")
    event_type = event.get("type", "")

    # Avoid responding to bot messages and updates
    if (event.get("bot_id") or
            event.get("subtype") in ["bot_message", "message_changed"]):
        return {"status": "ok"}

    # Handle messages asynchronously
    if event_type == "app_mention":
        logger.debug("Handling app mention in channel: %s", event)
        asyncio.create_task(handle_message_event(event))
    elif event_type == "message" and event.get("channel_type") == "im":
        asyncio.create_task(handle_message_event(event))

    return {"status": "ok"}
