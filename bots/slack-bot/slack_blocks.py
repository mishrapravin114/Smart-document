"""Slack Block Kit Builder for Smart Document Bot Messages.

This module provides functions to construct Slack Block Kit components
for the bot's messages. It handles the creation of structured message layouts
that include interactive elements like buttons and formatted text sections.

Block Kit is Slack's UI framework that allows for creating rich, interactive messages:
https://api.slack.com/block-kit

Dependencies:
    - json: For serializing data into button values
"""

import json
from typing import Tuple, List, Dict, Any
from utils import add_text_to_dict
from logger_config import get_logger

logger = get_logger("slack_blocks")

def response_block(
    question: str,
    answer: str,
    channel_id: str,
    thread_ts: str,
    message_ts: str,
    openai_response: Dict
) -> Tuple[str, List[Dict[str, Any]]]:
    """Create a formatted response block with error reporting button.

    Constructs a Slack message block that displays a question-answer pair
    along with an interactive button for reporting errors. The message uses
    Slack's Block Kit format for structured layout and interactivity.

    Args:
        question: The user's original question
        answer: The bot's response to the question
        channel_id: ID of the Slack channel where the message will appear
        thread_ts: Timestamp of the thread the message belongs to
        message_ts: Timestamp of the specific message

    Returns:
        tuple: Contains:
            - str: Plain text version of the message (for fallback/notifications)
            - list: List of Slack blocks forming the interactive message

    Block Structure:
        1. Section block with formatted question and answer
        2. Divider for visual separation
        3. Actions block containing the "Report an Error" button

    Example:
        >>> text, blocks = response_block(
        ...     "What is Python?",
        ...     "Python is a programming language.",
        ...     "C123456",
        ...     "1234567890.123456",
        ...     "1234567890.123457"
        ... )
    """
    text = f"*Question:*\n{question}\n\n*Answer:*\n{answer}"
    blocks = []
    question_blocks = add_text_to_dict("*Question*:\n", {"type": "section", "text": {"type": "mrkdwn"}}, question)
    answer_blocks = add_text_to_dict("*Answer*:\n", {"type": "section", "text": {"type": "mrkdwn"}}, answer)
    logger.info(f"Question blocks: {len(question)} {len(question_blocks)}")
    logger.info(f"Answer blocks: {len(answer)} {len(answer_blocks)}")
    
    blocks.extend(question_blocks)
    blocks.extend(answer_blocks)
    blocks.extend([
        {
            "type": "divider"
        },
        {
            "type": "actions",
            "elements": [
                {
                    "type": "button",
                    "style": "danger",
                    "text": {"type": "plain_text", "text": "Report an Error"},
                    "value": json.dumps({"channel_id": channel_id, "thread_ts": thread_ts, "message_ts": message_ts, 
                                         "openai_response": openai_response}),
                    "action_id": "report_error"
                }
            ]
        }
    ])
    return text, blocks
