import hmac
import hashlib
import time
from fastapi import HTTPException, Request
import os
from logger_config import get_logger

# Initialize security module logger
logger = get_logger("security")

# Get signing secret from environment
SLACK_SIGNING_SECRET = os.getenv("SLACK_SIGNING_SECRET")

async def verify_slack_request(request: Request) -> bool:
    """Verify that the request came from Slack using their signing secret.
    
    Implements Slack's request verification:
    1. Get timestamp and signature from headers
    2. Verify timestamp is recent (prevent replay attacks)
    3. Create base string from version, timestamp and body
    4. Calculate HMAC signature and compare
    
    Args:
        request (Request): FastAPI request object to verify
        
    Returns:
        bool: True if verification succeeds
        
    Raises:
        ValueError: If SLACK_SIGNING_SECRET is not set
        HTTPException: If verification fails
    """
    if not SLACK_SIGNING_SECRET:
        raise ValueError("SLACK_SIGNING_SECRET must be set")

    # Get Slack signature from headers
    slack_signature = request.headers.get("X-Slack-Signature", "")
    slack_timestamp = request.headers.get("X-Slack-Request-Timestamp", "")

    if not slack_signature or not slack_timestamp:
        logger.warning("Missing Slack signature headers")
        raise HTTPException(status_code=401, detail="Invalid request signature")

    # Check timestamp to prevent replay attacks (within 5 minutes)
    if abs(time.time() - int(slack_timestamp)) > 60 * 5:
        logger.warning("Request timestamp too old")
        raise HTTPException(status_code=401, detail="Request too old")

    # Get raw request body
    body = await request.body()
    base_string = f"v0:{slack_timestamp}:{body.decode()}"

    # Calculate signature
    signature = 'v0=' + hmac.new(
        SLACK_SIGNING_SECRET.encode(),
        base_string.encode(),
        hashlib.sha256
    ).hexdigest()

    # Compare signatures using constant time comparison
    if not hmac.compare_digest(signature, slack_signature):
        raise HTTPException(status_code=401, detail="Invalid request signature")

    return True 