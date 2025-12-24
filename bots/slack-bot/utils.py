"""Utility functions and constants for the Slack bot.

This module provides utility functions and constants for handling file types,
message formatting, and user interaction in the Slack bot. It includes support
for file type validation, Markdown to Slack format conversion, and user feedback
messages.

Constants:
    ALLOWED_FILE_TYPES: Mapping of file extensions to MIME types for documents
    IMAGE_FILE_TYPES: Mapping of file extensions to MIME types for images
    PROGRESS_MESSAGES: List of engaging progress messages for user feedback

Functions:
    extract_file_urls: Extract and categorize file URLs from Slack events
    convert_markdown_to_slack: Convert Markdown formatting to Slack format
    in_progress_message: Generate a random progress message for users
"""

import re
import random
import base64
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime, UTC, timedelta
import copy
# Define allowed file types to upload to OpenAI Assistant
ALLOWED_FILE_TYPES: Dict[str, str] = {
    # Text files
    '.c': 'text/x-c',
    '.cpp': 'text/x-c++',
    '.cs': 'text/x-csharp',
    '.css': 'text/css',
    '.doc': 'application/msword',
    '.docx': 'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
    '.go': 'text/x-golang',
    '.html': 'text/html',
    '.java': 'text/x-java',
    '.js': 'text/javascript',
    '.json': 'application/json',
    '.md': 'text/markdown',
    '.pdf': 'application/pdf',
    '.php': 'text/x-php',
    '.pptx': 'application/vnd.openxmlformats-officedocument.presentationml.presentation',
    '.py': 'text/x-python',
    '.rb': 'text/x-ruby',
    '.sh': 'application/x-sh',
    '.tex': 'text/x-tex',
    '.ts': 'application/typescript',
    '.txt': 'text/plain'
}

# Define image file types for MultiModalMessage
IMAGE_FILE_TYPES: Dict[str, str] = {
    '.jpg': 'image/jpeg',
    '.jpeg': 'image/jpeg',
    '.png': 'image/png',
    '.gif': 'image/gif',
    '.bmp': 'image/bmp',
    '.webp': 'image/webp'
}

def extract_file_urls(event: Dict[str, Any], slack_bot_token: str) -> Tuple[List[Dict[str, str]], List[Dict[str, str]]]:
    """Extract file URLs from Slack event, separating documents and images.
    
    This function processes a Slack event to find attached files, categorizes them
    as either documents or images based on their file extension or MIME type, and
    returns them with appropriate authentication tokens.
    
    Args:
        event: Slack event data containing file information
        slack_bot_token: Slack bot authentication token for accessing files
        
    Returns:
        A tuple containing:
            - List of document files with URLs and auth tokens
            - List of image files with URLs, auth tokens, and MIME types
            
    Note:
        Files are categorized based on both file extension and MIME type.
        Each file entry includes the private URL and bearer token for authentication.
    """
    document_files = []
    image_files = []
    
    # Check for files in the event
    files = event.get("files", [])
    for file in files:
        # Get the file URL
        url_private = file.get("url_private")
        if not url_private:
            continue
            
        # Check the file type
        file_name = url_private.lower()
        file_type = file.get("mimetype", "")
        
        # Check if it's an image file
        is_image = False
        for ext, mime_type in IMAGE_FILE_TYPES.items():
            if file_name.endswith(ext) or file_type.startswith('image/'):
                is_image = True
                image_files.append({
                    "url": url_private,
                    "auth_token": f"Bearer {slack_bot_token}",
                    "mimetype": file_type or mime_type
                })
                break
        
        if is_image:
            continue
            
        # Check if it's a supported document file
        for ext, mime_type in ALLOWED_FILE_TYPES.items():
            if file_name.endswith(ext) or file_type == mime_type:
                document_files.append({
                    "url": url_private,
                    "auth_token": f"Bearer {slack_bot_token}"
                })
                break
    
    return document_files, image_files

def convert_markdown_to_slack(md_text: str) -> str:
    """Convert Markdown text to Slack-compatible formatting.
    
    This function transforms standard Markdown syntax into Slack's message
    formatting syntax. It handles headings, bold, italic, strikethrough,
    code blocks, links, and lists.
    
    Args:
        md_text: Text containing Markdown formatting
        
    Returns:
        Text with Slack-compatible formatting
        
    Note:
        Supported conversions:
        - Headers (H1-H4) -> Bold
        - Bold (**text**) -> *text*
        - Italic (_text_) -> _text_
        - Strikethrough (~~text~~) -> ~text~
        - Code (`text`) -> `text`
        - Links ([text](url)) -> <url|text>
        - Lists (- item) -> • item
    """
    # Convert headings
    md_text = re.sub(r'^# (.*)', r'*\1*', md_text, flags=re.MULTILINE)  # H1 -> Bold
    md_text = re.sub(r'^## (.*)', r'*\1*', md_text, flags=re.MULTILINE)  # H2 -> Bold
    md_text = re.sub(r'^### (.*)', r'*\1*', md_text, flags=re.MULTILINE)  # H3 -> Bold
    md_text = re.sub(r'^#### (.*)', r'*\1*', md_text, flags=re.MULTILINE)  # H4 -> Bold
    
    # Convert other markdown elements
    md_text = re.sub(r'\*\*(.*?)\*\*', r'*\1*', md_text)  # Bold
    md_text = re.sub(r'_(.*?)_', r'_\1_', md_text)  # Italic
    md_text = re.sub(r'~~(.*?)~~', r'~\1~', md_text)  # Strikethrough
    md_text = re.sub(r'`([^`]+)`', r'`\1`', md_text)  # Code
    md_text = re.sub(r'\[([^\]]+)\]\((https?://[^\)]+)\)', r'<\2|\1>', md_text)  # Links
    md_text = re.sub(r'^- ', '• ', md_text, flags=re.MULTILINE)  # Lists
    
    return md_text

# List of fun progress messages
PROGRESS_MESSAGES: List[str] = [
    "🤔 Hmm... let me think about that, <@{}>...",
    "🧠 Processing your question at lightning speed, <@{}>...",
    "⚡ Consulting my vast knowledge banks, <@{}>...", 
    "🔮 Gazing into my crystal ball for you, <@{}>...",
    "🤖 Beep boop... computing response for <@{}>...",
    "📚 Flipping through my digital pages for <@{}>...",
    "💭 Deep in thought about your request, <@{}>...",
    "⏳ Time to work some AI magic for <@{}>...",
    "🎯 Zeroing in on the perfect answer for <@{}>...",
    "🌟 Channeling my inner genius for <@{}>...",
    "🔍 Searching far and wide for <@{}>...",
    "🎨 Crafting an artful response for <@{}>...",
    "🚀 Launching into problem-solving mode for <@{}>...",
    "🧪 Mixing up some digital brilliance for <@{}>...",
    "🎭 Getting into character to help <@{}>...",
    "🎪 Preparing a spectacular response for <@{}>...",
    "🌈 Collecting thoughts over the rainbow for <@{}>...",
    "🎶 Composing the perfect response for <@{}>...",
    "🎩 Pulling out all the tricks for <@{}>...",
    "🔮 Reading the digital tea leaves for <@{}>..."
]

def in_progress_message(user_id: str, channel_id: str) -> str:
    """Generate a random progress message for user feedback.
    
    Args:
        user_id: The Slack user ID to mention in the message
        channel_id: The Slack channel ID (unused, kept for interface consistency)
        thread_ts: Optional Slack thread timestamp to check age
        
    Returns:
        A randomly selected progress message with the user mention inserted,
        with additional warning if thread is old
        
    Note:
        Messages include emojis and playful language to enhance user engagement.
        The channel_id parameter is maintained for API consistency but not used.
        If thread_ts is provided and older than 30 days, adds a warning.
    """
    return random.choice(PROGRESS_MESSAGES).format(user_id)
    

def get_warning_message(thread_ts: str) -> str:
    """Generate a warning message for old threads.
    
    Args:
        thread_ts: The Slack thread timestamp
    """
    message = ""
    try:
        # Convert thread_ts to datetime (Slack timestamps are in format "1234567890.123456")
        thread_time = float(thread_ts.split('.')[0])
        thread_date = datetime.fromtimestamp(thread_time, UTC)
        
        # Check if thread is older than 30 days
        if thread_date < datetime.now(UTC) - timedelta(days=30):
            message = "\n⚠️ _Note: This thread is quite old (>30 days). Some context and files might be missing._"
    except (ValueError, IndexError):
        # If there's any error parsing the timestamp, skip the age check
        pass 
    return message     
 
def add_text_to_dict(title, template, text, max_length=2950):
    """Split text into chunks at exact max_length boundaries.
    
    Args:
        title: Title to add to the first chunk
        template: Template dictionary to use for each chunk
        text: Text to split into chunks
        max_length: Maximum length for each chunk
        
    Returns:
        List of dictionaries containing the text chunks
    """
    chunks = []
    first_chunk = True
    
    # Process text in chunks of max_length
    for i in range(0, len(text), max_length):
        chunk = text[i:i + max_length]
        new_entry = copy.deepcopy(template)
        new_entry["text"]["text"] = title + chunk if first_chunk else chunk
        chunks.append(new_entry)
        first_chunk = False
    
    return chunks   