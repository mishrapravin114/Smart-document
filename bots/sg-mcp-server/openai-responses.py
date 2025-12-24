from agents import Agent, Runner, FileSearchTool
from dotenv import load_dotenv
import os
import asyncio
from openai import AsyncOpenAI

load_dotenv(override=True)

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
client = AsyncOpenAI(api_key=OPENAI_API_KEY)


async def main():
    response = await client.responses.create(
        model="gpt-4o-mini",
        instructions="You are a helpful assistant. Quote your document sources",
        input="Explain what is LPR and list the features supported.",
        tools=[{
        "type": "file_search",
        "vector_store_ids": ["vs_67b1cec44f288191b8e70caf8f65ded7"]
    }])
    print(response.output_text)

if __name__ == "__main__":
    asyncio.run(main())

