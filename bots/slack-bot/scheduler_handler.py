"""Scheduler handler for managing background cleanup tasks.

This module manages the background scheduler that periodically cleans up old files
and thread mappings from the database. It uses APScheduler to run cleanup tasks
at specified intervals.

The scheduler is configured to:
    - Run cleanup tasks daily
    - Handle missed executions with a grace period
    - Operate asynchronously for better performance
    - Clean up both files and thread mappings
    - Support development testing modes

Functions:
    start_cleanup_task: Initializes and starts the cleanup scheduler
    stop_cleanup_task: Gracefully shuts down the scheduler
    _cleanup_old_entries: Internal function that performs the actual cleanup

Note:
    The scheduler can be configured for different intervals:
    - Production: Daily cleanup with 60-second grace period
    - Development: Optional minute-based cleanup for testing
"""

from db import cleanup_old_file_entries, cleanup_old_slack_threads
import asyncio
from datetime import datetime, timedelta, UTC
from apscheduler.schedulers.background import BackgroundScheduler
from typing import Union

def start_cleanup_task(scheduler: BackgroundScheduler) -> None:
    """Start the background task for daily cleanup operations.
    
    This function initializes a scheduled job that runs once per day to clean up
    old files and thread mappings. It includes a grace period for misfired jobs.
    
    Args:
        scheduler: The APScheduler instance to use for scheduling
        
    Note:
        The cleanup task runs daily and has a 60-second grace period for missed executions.
        For development/testing, there's a commented-out option to run every minute.
    """
    scheduler.add_job(_cleanup_old_entries, "interval", days=1, misfire_grace_time=60)
    # scheduler.add_job(_cleanup_old_entries, "interval", minutes=1, misfire_grace_time=60)
    scheduler.start() 

def stop_cleanup_task(scheduler: BackgroundScheduler) -> None:
    """Gracefully shut down the cleanup scheduler.
    
    Args:
        scheduler: The APScheduler instance to shut down
        
    Note:
        This ensures any running cleanup tasks are completed before shutdown.
        Prevents data corruption from interrupted cleanup operations.
    """
    scheduler.shutdown()
    
def _cleanup_old_entries() -> None:
    """Execute the cleanup of old files and thread mappings.
    
    This internal function runs the asynchronous cleanup operations for both
    files and thread mappings. It uses asyncio.run to handle the async calls
    in a synchronous context.
    
    Note:
        - This is an internal function called by the scheduler
        - Handles both file and thread cleanup in sequence
        - Uses asyncio.run for async operation compatibility
        - The commented-out code shows testing options for shorter intervals
    """
    asyncio.run(cleanup_old_file_entries())  # ago=datetime.now(UTC) - timedelta(minutes=1)))
    asyncio.run(cleanup_old_slack_threads()) # ago=datetime.now(UTC) - timedelta(minutes=1)))