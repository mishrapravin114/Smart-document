# Initialize Slack client
import os 
from slack_sdk import WebClient
from slack_sdk.errors import SlackApiError
from logger_config import get_logger

logger = get_logger("slack_bot_setup")

slack_token = os.environ.get("SLACK_BOT_TOKEN")
if not slack_token:
    raise ValueError("SLACK_BOT_TOKEN environment variable is not set")
slack_client = WebClient(token=slack_token)

# Get bot user ID at startup
try:
    bot_info = slack_client.auth_test()
    BOT_ID = bot_info["user_id"]
    logger.info(f"Bot initialized with ID: {BOT_ID}")
except SlackApiError as e:
    logger.error("Error getting bot ID: %s", e.response['error'])
    raise