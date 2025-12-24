from slack_sdk import WebClient
from slack_sdk.errors import SlackApiError
import os
from slack_bot_setup import slack_client, BOT_ID, slack_token
from logger_config import get_logger

# Initialize logger
logger = get_logger("commands")  # sg-slack-bot.commands


async def handle_slack_commands(form_data: dict) -> dict:
    """Handle Slack slash commands"""
    command = form_data.get("command")
    logger.debug("Handling command: %s", command)
    
    if command == "/ping":
        return {
            "response_type": "ephemeral",  # Only visible to the user who sent the command
            "text": "Pong! 🏓 v1.2.3"
        }
    
    logger.warning("Unknown command received: %s", command)
    return {
        "response_type": "ephemeral",  # Only visible to the user who sent the command
        "text": "Unknown command"
    } 