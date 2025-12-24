import os
from openai import AsyncOpenAI
from logger_config import get_logger
from typing import List, Dict, Optional, Union, Any, Tuple
import requests
import tempfile
import os
from pathlib import Path
from utils import ALLOWED_FILE_TYPES, IMAGE_FILE_TYPES
import logging
import base64
import json
import asyncio
from db import store_slack_thread, store_file, get_slack_thread

thread_store = {}


# Initialize logger using the consistent get_logger function
logger = get_logger("llm_assistant")
logger.setLevel(logging.DEBUG)

# Get OpenAI configuration from environment
OPENAI_ASSISTANT_ID = os.environ.get("OPENAI_ASSISTANT_ID")
if not OPENAI_ASSISTANT_ID:
    raise ValueError("OPENAI_ASSISTANT_ID environment variable is not set")
logger.info("OPENAI_ASSISTANT_ID: %s", OPENAI_ASSISTANT_ID)

# Initialize OpenAI client
client = AsyncOpenAI()

async def send_message_to_assistant_openai(
    thread_ts: str,
    user_message: str,
    file_paths: Optional[List[Dict[str, str]]] = None,
    image_paths: Optional[List[Dict[str, str]]] = None
) -> Tuple[str, Dict]:
    """Send a message to the OpenAI assistant with text and optional images.
    
    This implementation uses the direct OpenAI API Beta Assistants interface.
    Images are uploaded as files and attached to the message.
    
    Args:
        thread_ts: The timestamp of the thread to send the message to
        user_message: The text message from the user
        file_paths: Optional list of document file paths from Slack
        image_paths: Optional list of image file paths from Slack
        
    Returns:
        The assistant's text response
    """
 
    
    # Create message content with text and images
    content = await create_content_to_send(client, user_message, file_paths, image_paths)
    
    if thread_ts not in thread_store:
        if thread_data := await get_slack_thread(thread_ts):
            thread_id = thread_data.openai_thread_id
            thread_store[thread_ts] = thread_id
        else:
            thread = await client.beta.threads.create()
            thread_store[thread_ts] = thread.id
            thread_id = thread.id
            await store_slack_thread(thread_ts, thread_id)
    else:
        thread_id = thread_store[thread_ts]
    
    # Create a thread with the user's message
    await client.beta.threads.messages.create(thread_id=thread_id, role="user", content=content) # type: ignore
    
    # Run the assistant on the thread and wait for completion
    run = await client.beta.threads.runs.create_and_poll(
        thread_id=thread_id, 
        assistant_id=str(OPENAI_ASSISTANT_ID)
    )
    
    if run.status == "completed":
        # Get messages from the completed run
        messages = await client.beta.threads.messages.list(thread_id=thread_id)
        
        # Clean up any uploaded image files
        await delete_uploaded_images(client,content, delete_now=False)
        
        # Extract the text from the response
        # Note: We need to handle different content types safely
        try:       
            text =  messages.data[0].content[0].text.value # type: ignore
            tokens_used_str = f"\n\n_*Tokens used:* {'{:,}'.format(run.usage.total_tokens)}_" # type: ignore
            assitant_message_id = messages.data[0].id 
            user_message_id = messages.data[1].id 
            
            return  text + tokens_used_str, {"thread_id": thread_id, "assitant_message_id": assitant_message_id, "user_message_id": user_message_id, 
                                         "tokens_used": run.usage.total_tokens} # type: ignore
        except Exception as e:
            logger.error(f"Error extracting response text: {str(e)}")
            return f"Error extracting response: {str(e)}", {"thread_id": thread_id}
    else:
        # Clean up any uploaded image files
        await delete_uploaded_images(client, content, delete_now=True)
        
        # Return error message if available, otherwise a generic error
        error_message = "The assistant encountered an error processing your request."
        if hasattr(run, 'last_error') and run.last_error:
            if hasattr(run.last_error, 'message'):
                error_message = run.last_error.message
        
        return error_message, {"thread_id": thread_id}



async def delete_uploaded_images(client, content, delete_now) -> None:
    """Delete any uploaded image files to clean up resources.
    
    Args:
        client: The AsyncOpenAI client
        content: The message content that may contain uploaded images
        delete_now: Whether to delete the image file immediately    
    """
    for item in content:
        # Only process image_file type content blocks
        if item.get("type") == "image_file":
            file_id = item.get('image_file', {}).get('file_id')
            if file_id:
                try:
                    if delete_now:
                        await client.file.delete(file_id)
                    else:
                        await store_file(file_id)
                    logger.info(f"Schedule deletion of image file: {file_id}")
                except Exception as e:
                    logger.error(f"Failed to schedule deletion image file {file_id}: {str(e)}")


async def create_content_to_send(
    client, 
    user_message: str, 
    file_paths: Optional[List[Dict[str, str]]] = None, 
    image_paths: Optional[List[Dict[str, str]]] = None
) -> List[Dict[str, Any]]:
    """Create content for OpenAI message, handling text and images.
    
    This function:
    1. Adds the user's text message
    2. Downloads images from Slack URLs 
    3. Creates temporary files for the images
    4. Uploads the images to OpenAI
    5. Adds the uploaded image files to the message content
    
    Args:
        client: The AsyncOpenAI client
        user_message: The text message from the user
        file_paths: Optional list of document file paths
        image_paths: Optional list of image file paths
        
    Returns:
        A list of content blocks for the OpenAI message
    """
    # Initialize content with text message
    content = []
    content.append({"type": "text", "text": user_message})
    
    # Process images if provided
    if image_paths:
        # Create a temporary directory for image processing
        with tempfile.TemporaryDirectory(delete=True) as temp_dir:
            for image_path in image_paths:
                try:
                    # Download image from Slack with authorization
                    url = str(image_path.get("url", ""))
                    auth_token = str(image_path.get("auth_token", ""))
                    
                    logger.debug(f"Downloading image from: {url}")
                    response = requests.get(
                        url, 
                        allow_redirects=True, 
                        headers={"Authorization": auth_token}
                    )

                    if response.status_code == 200:
                        # Create a unique filename from the URL
                        filename = Path(url).name
                        temp_image_path = os.path.join(temp_dir, filename)
                        
                        # Save the image content to a temporary file
                        with open(temp_image_path, "wb") as file:
                            file.write(response.content)
                        
                        logger.debug(f"Saved image to temporary file: {temp_image_path}")
                        
                        # Upload the image to OpenAI with 'vision' purpose
                        with open(temp_image_path, "rb") as file_obj:
                            file_upload = await client.files.create(
                                file=file_obj, 
                                purpose="vision"
                            )
                        
                        logger.debug(f"Uploaded image to OpenAI with ID: {file_upload.id}")
                        
                        # Add the uploaded image to the content
                        content.append({
                            "type": "image_file", 
                            "image_file": {"file_id": file_upload.id}
                        })
                    else:
                        logger.error(f"Failed to download image: HTTP {response.status_code}")
                except Exception as e:
                    logger.error(f"Error processing image: {str(e)}")
    
    return content



async def get_openai_messages(openai_response: Dict) -> Tuple[str, str]:
    question = await client.beta.threads.messages.retrieve(
        message_id=openai_response["user_message_id"],
        thread_id=openai_response["thread_id"]
    )
    
    answer = await client.beta.threads.messages.retrieve(
        message_id=openai_response["assitant_message_id"],
        thread_id=openai_response["thread_id"]
    )
    return question.content[0].text.value, answer.content[0].text.value # type: ignore
    
async def main():
    """Test function to directly interact with the assistant.
    
    This can be run directly with: python llm_assistant.py
    """
    try:
        # Load environment variables if running directly
        from dotenv import load_dotenv
        load_dotenv(override=True)
        
        # Simple test message
        logger.info("Testing assistant with a simple message...")
        response = await send_message_to_assistant_openai(thread_ts="1714739200.000000", user_message="What's the current date?")
        logger.info(f"Assistant response: {response}")
        
        # Demonstrate handling errors
        logger.info("Testing error handling...")
        try:
            # Attempt to send a message with an invalid image path to test error handling
            invalid_image = [{"url": "https://example.com/nonexistent.jpg", "auth_token": "invalid_token"}]
            error_response = await send_message_to_assistant_openai(thread_ts="1714739200.000000", user_message="Test with invalid image", image_paths=invalid_image)
            logger.info(f"Error handling response: {error_response}")
        except Exception as e:
            logger.error(f"Error test caught exception as expected: {str(e)}")
        
        logger.info("Test completed successfully")
    except Exception as e:
        logger.error(f"Error in main: {str(e)}")

if __name__ == "__main__":
    # Run the main function when the script is executed directly
    asyncio.run(main())
