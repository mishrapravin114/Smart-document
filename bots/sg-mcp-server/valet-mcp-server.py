import os
import logging
from typing import Optional, List, Dict, Any, TypedDict

from fastmcp import FastMCP # The core MCP server library
from openai import AsyncOpenAI # Using AsyncOpenAI for non-blocking calls
from dotenv import load_dotenv
from pydantic import BaseModel, Field # For defining structured input/output if needed

# --- Configuration ---
load_dotenv()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
ASSISTANT_ID = os.getenv("ASSISTANT_ID") # Replace with your actual Assistant ID

if not OPENAI_API_KEY:
    raise ValueError("OPENAI_API_KEY environment variable not set.")
if not ASSISTANT_ID:
    raise ValueError("ASSISTANT_ID environment variable not set.")

# Initialize OpenAI client
aclient = AsyncOpenAI(api_key=OPENAI_API_KEY)

# --- Logging Setup ---
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# --- Define TypedDicts or Pydantic Models for Tool Outputs (recommended for clarity) ---
# FastMCP uses type hints to generate schemas. Pydantic models or TypedDicts are good for this.

class AssistantResponseContent(TypedDict):
    content: str
    source_references: Optional[List[str]]

class GetAssistantContextOutput(TypedDict):
    assistant_response: AssistantResponseContent
    conversation_context_id: Optional[str]
    operation_status: str
    error_message: Optional[str]

class StartConversationOutput(TypedDict):
    conversation_context_id: str
    status: str
    error_message: Optional[str]

class PingOutput(TypedDict):
    status: str
    timestamp: str
    assistant_service_status: str

# --- Initialize FastMCP Server ---
# The name provided here will be part of the server's identification in MCP.
mcp_server = FastMCP(
    name="OpenAIAssistantUserManualServer",
    description="Provides access to an OpenAI Assistant trained on user manuals.",
    # You can add more server-level metadata here if needed
    # prefix="/mcp" # Optional: if you want all tools under a specific path prefix
)

# --- Tool Definitions ---
# FastMCP uses the @mcp_server.tool() decorator.
# Type hints for arguments and return types are crucial as FastMCP uses them
# to generate the MCP schema for the tool. Docstrings are also used for descriptions.

@mcp_server.tool()
async def get_assistant_context(
    user_prompt: str,
    conversation_context_id: Optional[str] = None,
    # metadata_filters: Optional[Dict[str, Any]] = None # Add if needed
) -> GetAssistantContextOutput:
    """
    Retrieves contextual information from the OpenAI Assistant based on user manuals.

    Args:
        user_prompt: The natural language prompt for the OpenAI Assistant.
        conversation_context_id: Existing conversation/thread ID to maintain context.
        # metadata_filters: Optional metadata to help guide the assistant.
    """
    thread_id = conversation_context_id
    logger.info(f"Tool 'get_assistant_context' called. User prompt: '{user_prompt}', Thread ID: {thread_id}")

    try:
        if not thread_id:
            logger.info("No thread ID provided, creating a new thread.")
            thread = await aclient.beta.threads.create()
            thread_id = thread.id
            logger.info(f"New thread created: {thread_id}")

        await aclient.beta.threads.messages.create(
            thread_id=thread_id,
            role="user",
            content=user_prompt
        )
        logger.info(f"Message added to thread {thread_id}.")

        run = await aclient.beta.threads.runs.create_and_poll(
            thread_id=thread_id,
            assistant_id=ASSISTANT_ID,
        )
        logger.info(f"Run created and polled for thread {thread_id}. Status: {run.status}")

        if run.status == 'completed':
            messages = await aclient.beta.threads.messages.list(thread_id=thread_id, order="desc", limit=1)
            assistant_message_content = "No response from assistant."
            if messages.data and messages.data[0].content:
                for content_block in messages.data[0].content:
                    if content_block.type == 'text':
                        assistant_message_content = content_block.text.value
                        break
            
            # Placeholder for actual source reference extraction
            source_refs_placeholder: Optional[List[str]] = None 

            return GetAssistantContextOutput(
                assistant_response=AssistantResponseContent(
                    content=assistant_message_content,
                    source_references=source_refs_placeholder
                ),
                conversation_context_id=thread_id,
                operation_status="success",
                error_message=None
            )
        elif run.status in ['requires_action']:
            logger.warning(f"Run for thread {thread_id} requires action. This tool does not handle assistant tool calls.")
            return GetAssistantContextOutput(
                assistant_response=AssistantResponseContent(
                    content="Assistant run requires further action not supported by this tool.",
                    source_references=None
                ),
                conversation_context_id=thread_id,
                operation_status="requires_action",
                error_message=f"Run status: {run.status}. Assistant tool calls are not handled here."
            )
        else:
            error_detail = f"Assistant run failed with status: {run.status}."
            if run.last_error:
                error_detail += f" Details: {run.last_error.message}"
            logger.error(f"Run for thread {thread_id} ended with status: {run.status}. Error: {error_detail}")
            return GetAssistantContextOutput(
                assistant_response=AssistantResponseContent(
                    content="Failed to get response from assistant.",
                    source_references=None
                ),
                conversation_context_id=thread_id,
                operation_status="assistant_error",
                error_message=error_detail
            )

    except Exception as e:
        logger.exception("Error in 'get_assistant_context' tool")
        return GetAssistantContextOutput(
            assistant_response=AssistantResponseContent(
                content="An internal error occurred.",
                source_references=None
            ),
            conversation_context_id=thread_id, # Can be None if thread creation failed early
            operation_status="error",
            error_message=str(e)
        )

@mcp_server.tool()
async def start_conversation(
    initial_prompt_info: Optional[str] = None
) -> StartConversationOutput:
    """
    Starts a new conversation thread with the OpenAI Assistant.

    Args:
        initial_prompt_info: Optional high-level context for the new conversation.
    """
    logger.info(f"Tool 'start_conversation' called. Initial info: '{initial_prompt_info}'")
    try:
        thread_payload: Dict[str, Any] = {}
        if initial_prompt_info:
            thread_payload["messages"] = [
                {
                    "role": "user",
                    "content": f"New conversation started. Context: {initial_prompt_info}"
                }
            ]
        thread = await aclient.beta.threads.create(**thread_payload)
        logger.info(f"New conversation thread created: {thread.id}")
        return StartConversationOutput(
            conversation_context_id=thread.id,
            status="success",
            error_message=None
        )
    except Exception as e:
        logger.exception("Error in 'start_conversation' tool")
        return StartConversationOutput(
            conversation_context_id="", # Indicate failure
            status="error",
            error_message=str(e)
        )

@mcp_server.tool()
async def ping_assistant_service() -> PingOutput:
    """
    Performs a health check on this MCP server and its connection to the OpenAI Assistant service.
    """
    logger.info("Tool 'ping_assistant_service' called.")
    from datetime import datetime, timezone

    assistant_status = "unknown"
    error_message = None
    try:
        await aclient.beta.assistants.retrieve(assistant_id=ASSISTANT_ID)
        assistant_status = "ok"
        logger.info("Ping: Successfully connected to OpenAI Assistant service.")
    except Exception as e:
        logger.error(f"Ping: Error connecting to OpenAI Assistant service: {e}")
        assistant_status = "error"
        error_message = str(e)

    return PingOutput(
        status="ok" if assistant_status == "ok" else "degraded",
        timestamp=datetime.now(timezone.utc).isoformat(),
        assistant_service_status=f"{assistant_status}{f': {error_message}' if error_message else ''}"
    )

# --- Main Entry Point to Run the Server ---
if __name__ == "__main__":
    # This will start the FastMCP server.
    # By default, it might try to run using an HTTP server (like uvicorn if FastAPI is detected or its own).
    # It can also run with other transports like 'stdio' if configured.
    # `mcp_server.run()` is a convenience method.
    # For more control, you might use `fastmcp run your_file.py:mcp_server` from the CLI
    # or integrate it into a Uvicorn call if FastMCP generates a FastAPI app.

    logger.info("Starting FastMCP server for OpenAI Assistant...")
    # The run command can take arguments for host, port, transport, etc.
    # Example: mcp_server.run(host="0.0.0.0", port=8000, transport="sse")
    # For simplicity, using default run. Check FastMCP docs for advanced run options.
    mcp_server.run()

    # To run with uvicorn if FastMCP exposes a FastAPI app (often it does or can):
    # import uvicorn
    # # Assuming mcp_server.app is the FastAPI instance (this depends on FastMCP's internals)
    # if hasattr(mcp_server, 'app') and mcp_server.app:
    #     uvicorn.run(mcp_server.app, host="0.0.0.0", port=8000)
    # else:
    #     logger.info("Running with mcp_server.run(). For Uvicorn, ensure mcp_server.app is exposed.")
    #     mcp_server.run() # Default run if .app is not directly exposed or for other transports
