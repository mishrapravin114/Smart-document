import logging
import os
from dotenv import load_dotenv
import sys

APP_NAME = "sg-slack-bot"

def setup_logging():
    APP_LOG_LEVEL = os.getenv('APP_LOG_LEVEL', 'INFO')  # Default to INFO level if not set

    # Configure root logger first
    root_logger = logging.getLogger()
    root_logger.setLevel(getattr(logging, APP_LOG_LEVEL))

    # Create console handler with proper formatting
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(getattr(logging, APP_LOG_LEVEL))
    formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    console_handler.setFormatter(formatter)

    # Add the handler to the root logger
    if not root_logger.handlers:
        root_logger.addHandler(console_handler)

    # We've removed the autogen-specific logger setup


def get_logger(module: str = "") -> logging.Logger:
    """Get logger with consistent app name prefix."""
 
    APP_LOG_LEVEL = os.getenv('APP_LOG_LEVEL', 'INFO')  # Default to INFO level if not set
    logger_name = f"{APP_NAME}.{module}" if module else APP_NAME
    logger = logging.getLogger(logger_name)
    
    # Set the log level
    log_level = getattr(logging, APP_LOG_LEVEL)
    logger.setLevel(log_level)
    
    # Create console handler with proper formatting
    console_handler = logging.StreamHandler(sys.stdout)
    formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    console_handler.setFormatter(formatter)
    console_handler.setLevel(log_level)
    
    # Ensure this specific logger has a handler (some libraries might remove handlers)
    if not logger.handlers and not logger.propagate:
        logger.addHandler(console_handler)
    
    return logger 