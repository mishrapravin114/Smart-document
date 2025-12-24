"""Database models and operations for the Slack bot.

This module handles database operations for storing and managing OpenAI file references
and Slack thread mappings. It uses Tortoise ORM for database operations and includes
automatic cleanup of old entries.

Models:
    FileEntry: Stores OpenAI file IDs with creation timestamps
    SlackThread: Maps Slack thread timestamps to OpenAI thread IDs

Functions:
    init_db: Initializes the database connection
    store_file: Stores a new file entry
    store_slack_thread: Stores a new Slack thread mapping
    get_slack_thread: Retrieves a Slack thread mapping
    cleanup_old_file_entries: Removes old file entries
    cleanup_old_slack_threads: Removes old thread mappings

Database Schema:
    - SQLite database with automatic schema generation
    - Automatic cleanup of old records (30-day retention)
    - Asynchronous operations for better performance
    - Exception handling for database operations
"""

from tortoise import fields, Tortoise
from tortoise.models import Model
from tortoise.contrib.fastapi import register_tortoise
from fastapi import FastAPI
from datetime import datetime, timedelta, UTC
import openai
from logger_config import get_logger
from typing import Optional, Dict
import os
# Initialize logger
logger = get_logger("db")

class FileEntry(Model):
    """Model for tracking OpenAI file references.
    
    This model stores references to files uploaded to OpenAI, allowing for
    tracking and automatic cleanup of old files.
    
    Attributes:
        file_id (str): The OpenAI file ID (primary key)
        created_at (datetime): Timestamp when the file was stored
    """
    file_id = fields.CharField(max_length=255, pk=True)
    created_at = fields.DatetimeField(auto_now_add=True)

class SlackThread(Model):
    """Model for mapping Slack threads to OpenAI threads.
    
    This model maintains the relationship between Slack conversation threads
    and their corresponding OpenAI Assistant threads.
    
    Attributes:
        thread_ts (str): The Slack thread timestamp (primary key)
        created_at (datetime): Timestamp when the mapping was created
        openai_thread_id (str): The corresponding OpenAI thread ID
    """
    thread_ts = fields.CharField(max_length=255, pk=True)
    created_at = fields.DatetimeField(auto_now_add=True)
    openai_thread_id = fields.CharField(max_length=255)

def init_db(app: FastAPI) -> None:
    """Initialize the database connection and create tables.
    
    This function sets up the SQLite database connection using Tortoise ORM
    and automatically generates the database schema.
    
    Args:
        app: The FastAPI application instance
        
    Note:
        - Uses SQLite database for simplicity
        - Automatically creates tables if they don't exist
        - Adds exception handlers for database errors
    """
    DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///data/smart_document_slack_bot.db")
    logger.info(f"DATABASE_URL: {DATABASE_URL}")
    register_tortoise(
        app,
        db_url=DATABASE_URL,
        modules={"models": ["db"]},
        generate_schemas=True,
        add_exception_handlers=True,
    )

async def store_file(file_id: str) -> dict:
    """Store a new OpenAI file reference.
    
    Creates a new entry in the database to track an uploaded OpenAI file.
    
    Args:
        file_id: The OpenAI file ID to store
        
    Returns:
        dict: Confirmation message
        
    Note:
        The file will be automatically cleaned up after 30 days.
    """
    await FileEntry.create(file_id=file_id)
    return {"message": "File ID stored"}

async def store_slack_thread(thread_ts: str, openai_thread_id: str) -> dict:
    """Store a mapping between Slack and OpenAI thread IDs.
    
    Creates a new entry mapping a Slack conversation thread to its
    corresponding OpenAI Assistant thread.
    
    Args:
        thread_ts: The Slack thread timestamp
        openai_thread_id: The OpenAI thread ID
        
    Returns:
        dict: Confirmation message
        
    Note:
        The mapping will be automatically cleaned up after 30 days.
    """
    await SlackThread.create(thread_ts=thread_ts, openai_thread_id=openai_thread_id)
    return {"message": "Slack thread stored"}

async def get_slack_thread(thread_ts: str) -> Optional[SlackThread]:
    """Retrieve a Slack thread mapping by timestamp.
    
    Looks up the OpenAI thread ID corresponding to a Slack conversation.
    
    Args:
        thread_ts: The Slack thread timestamp to look up
        
    Returns:
        SlackThread: The thread mapping if found, None otherwise
        
    Note:
        Returns None if the thread mapping doesn't exist or has been cleaned up.
    """
    return await SlackThread.get_or_none(thread_ts=thread_ts)

async def cleanup_old_file_entries(ago: datetime = datetime.now(UTC) - timedelta(days=30)) -> None:
    """Find and delete file entries older than the specified date.
    
    This function performs two cleanup operations:
    1. Deletes the actual files from OpenAI's storage
    2. Removes the corresponding database entries
    
    Args:
        ago: The cutoff date for old entries (defaults to 30 days ago)
            
    Note:
        - Uses OpenAI's API to delete the actual files
        - Logs the IDs of deleted files
        - Runs asynchronously for better performance
    """
    old_files = await FileEntry.filter(created_at__lt=ago).all()

    if old_files:
        client = openai.AsyncOpenAI()
        file_ids = [file.file_id for file in old_files]
        logger.info("Deleting old files: %s", file_ids)
        for file_id in file_ids:
            await client.files.delete(file_id)
        await FileEntry.filter(created_at__lt=ago).delete()

async def cleanup_old_slack_threads(ago: datetime = datetime.now(UTC) - timedelta(days=30)) -> None:
    """Find and delete Slack thread mappings older than the specified date.
    
    Removes old thread mappings from the database to prevent unbounded growth.
    
    Args:
        ago: The cutoff date for old entries (defaults to 30 days ago)
        
    Note:
        - Only deletes the mapping, not the actual Slack or OpenAI threads
        - Logs the count of deleted mappings
        - Runs asynchronously for better performance
    """
    # Count before deletion for logging
    count = await SlackThread.filter(created_at__lt=ago).count()
    if count > 0:
        logger.info("Deleting %d old thread mappings", count)
        await SlackThread.filter(created_at__lt=ago).delete()
