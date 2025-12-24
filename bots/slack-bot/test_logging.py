"""
Simple script to test logging configuration.
Run with: python test_logging.py
"""
import logging
from logger_config import get_logger
import os

def test_logging():
    # Get loggers at different levels
    app_logger = get_logger()
    module_logger = get_logger("test")
    
    # Log messages at different levels
    print("\n=== TESTING LOGGING LEVELS ===")
    
    app_logger.debug("App DEBUG message")
    app_logger.info("App INFO message")
    app_logger.warning("App WARNING message") 
    app_logger.error("App ERROR message")
    
    module_logger.debug("Module DEBUG message")
    module_logger.info("Module INFO message")
    module_logger.warning("Module WARNING message")
    module_logger.error("Module ERROR message")
    
    # Check configuration
    print("\n=== LOGGING CONFIGURATION ===")
    print(f"App logger level: {logging.getLevelName(app_logger.level)}")
    print(f"Module logger level: {logging.getLevelName(module_logger.level)}")
    print(f"Root logger level: {logging.getLevelName(logging.getLogger().level)}")
    print(f"Effective app logger level: {logging.getLevelName(app_logger.getEffectiveLevel())}")
    print(f"APP_LOG_LEVEL env var: {os.environ.get('APP_LOG_LEVEL', 'Not set')}")
    
    # Check handlers
    print("\n=== HANDLERS ===")
    print(f"App logger has {len(app_logger.handlers)} direct handlers")
    print(f"Module logger has {len(module_logger.handlers)} direct handlers")
    print(f"Root logger has {len(logging.getLogger().handlers)} handlers")
    
    # Success message
    print("\n=== TEST COMPLETE ===")
    print("If you can see log messages above, logging is working!")
    print("If you only see WARNING and ERROR, but not DEBUG and INFO, your log level is set to WARNING.")
    print("Check your .env file and set APP_LOG_LEVEL=DEBUG for maximum verbosity.")

if __name__ == "__main__":
    test_logging() 