"""FastAPI application for the Smart Document Slack Bot.

This module serves as the main entry point for the Slack bot application. It handles
HTTP endpoints for Slack events, commands, and interactivity. The application uses
FastAPI for routing, security verification for Slack requests, and includes automatic
cleanup of old files and threads.

Features:
    - Health check endpoint (/ping)
    - Slack events handling (/slack/events)
    - Slash commands support (/slack/commands)
    - Automatic database cleanup
    - Logging configuration
    - Security verification

Environment Variables:
    - SLACK_BOT_TOKEN: Slack bot user token
    - SLACK_SIGNING_SECRET: Slack signing secret for request verification
    - APP_LOG_LEVEL: Logging level (default: DEBUG)
    - OPENAI_API_KEY: OpenAI API key
    - OPENAI_ASSISTANT_ID: OpenAI Assistant ID
"""
from dotenv import load_dotenv
# Load environment variables at startup
load_dotenv(override=True)

import os
from fastapi import FastAPI, Request, Form, Depends, Response, status
from fastapi.responses import JSONResponse, HTMLResponse
from pydantic import BaseModel
import logging
from typing import Dict, Any, Optional
import asyncio
import hmac
import hashlib
import time
from logger_config import get_logger, setup_logging
from slack_event_handler import handle_slack_events
from slack_command_handler import handle_slack_commands
from slack_interactivity_handler import handle_slack_interactivity
from security import verify_slack_request

from db import init_db
import scheduler_handler 
from contextlib import asynccontextmanager
from apscheduler.schedulers.background import BackgroundScheduler



# Initialize logger for the API module
setup_logging()
logger = get_logger("api")  # sg-slack-bot.api

# Print logging setup information for debugging
print(f"======= LOGGING CONFIGURATION =======")
print(f"Root logger effective level: {logging.getLevelName(logging.getLogger().getEffectiveLevel())}")
print(f"App logger effective level: {logging.getLevelName(logger.getEffectiveLevel())}")
print(f"Root logger has {len(logging.getLogger().handlers)} handlers")
print(f"App logger has {len(logger.handlers)} handlers")
print(f"=====================================")

logger.info("Starting the application")
logger.debug("This is a debug message - should appear if log level is DEBUG")

# Initialize the scheduler
scheduler = BackgroundScheduler()

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage application lifecycle events.
    
    This context manager handles startup and shutdown events for the FastAPI application.
    It starts the cleanup scheduler on startup and ensures graceful shutdown.
    
    Args:
        app: The FastAPI application instance
        
    Yields:
        None: Control is yielded back to FastAPI during application runtime
    """
    # Startup
    scheduler_handler.start_cleanup_task(scheduler)
    yield
    # Shutdown
    scheduler_handler.stop_cleanup_task(scheduler)

# Initialize FastAPI app
app = FastAPI(
    title="Smart Document Slack Bot",
    description="A Slack bot that responds to messages and commands",
    lifespan=lifespan
)

# Initialize the database
init_db(app)

@app.get("/ping")
async def ping() -> Dict[str, str]:
    """Health check endpoint.
    
    A simple endpoint to verify the application is running and responsive.
    
    Returns:
        dict: Simple pong response for health checks
    """
    logger.debug("Ping endpoint called")
    return {"message": "pong"}

@app.post("/slack/events")
async def slack_events(request: Request) -> Dict[str, Any]:
    """Handle incoming Slack events.
    
    This endpoint receives events from Slack, including:
    - message.im (direct messages)
    - app_mention (when bot is mentioned in channels)
    
    Args:
        request: FastAPI request object containing Slack event data
        
    Returns:
        dict: Response to Slack
        
    Raises:
        HTTPException: If request verification fails or processing fails
    """
    # Verify the request came from Slack
    await verify_slack_request(request)
    
    # Get the JSON payload from the request
    data = await request.json()
    return await handle_slack_events(data)

@app.post("/slack/commands")
async def slack_commands(request: Request) -> Dict[str, Any]:
    """Handle Slack slash commands.
    
    Currently supports:
    - /ping: Responds with "Pong! 🏓"
    
    Args:
        request: FastAPI request object containing command data
        
    Returns:
        dict: Response to show in Slack
        
    Raises:
        HTTPException: If request verification fails or command is invalid
    """
    # Verify the request came from Slack
    await verify_slack_request(request)
    
    # Slack sends command data as form data
    form_data = await request.form()
    return await handle_slack_commands(dict(form_data))

@app.post("/slack/interactivity")
async def slack_interactivity(request: Request) -> Dict[str, Any]:
    """Handle Slack interactive components.
    
    This endpoint processes interactive messages from Slack, such as
    button clicks, menu selections, and other interactive components.
    
    Args:
        request: FastAPI request object containing interaction data
        
    Returns:
        Dict[str, Any]: Response to send back to Slack with modal action
        
    Raises:
        HTTPException: If request verification fails
    """
    # Verify the request came from Slack
    await verify_slack_request(request)
    
    # Process the interaction in background
    asyncio.create_task(handle_slack_interactivity(request))
    
    # Return response to close the modal
    return {
        "response_action": "clear"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app:app",
        host="0.0.0.0",
        port=8000,
        reload=True  # Enable auto-reload
    )
