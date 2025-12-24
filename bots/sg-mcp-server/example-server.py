# server.py
from mcp.server.fastmcp import FastMCP
from openai import AsyncOpenAI
from dotenv import load_dotenv
import os

load_dotenv(override=True)

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

client = AsyncOpenAI(api_key=OPENAI_API_KEY)

# Create an MCP server with timeout configuration
mcp = FastMCP(
    "Smart Document Knowledge Base",
    timeout=60  # Set timeout to 60 seconds
)


# Add an addition tool
@mcp.tool()
def add(a: int, b: int) -> int:
    """Add two numbers"""
    return a + b

@mcp.tool()
async def get_definition(prompt: str) -> str:
    """Get information specific to products, API, design, and terms"""
    print("Calling openAI")
    response = await client.responses.create(
        model="gpt-4o-mini",
        instructions="You are a helpful assistant. Quote your document sources",
        input=prompt,
        tools=[{
        "type": "file_search",
        "vector_store_ids": ["vs_67b1cec44f288191b8e70caf8f65ded7"]
    }])
    print(response.output_text)
    return response.output_text

# Add a dynamic greeting resource
@mcp.resource("greeting://{name}")
def get_greeting(name: str) -> str:
    """Get a personalized greeting"""
    return f"Hello, {name}!"

if __name__ == "__main__":
    print("Starting MCP server")
    mcp.run(transport="sse")