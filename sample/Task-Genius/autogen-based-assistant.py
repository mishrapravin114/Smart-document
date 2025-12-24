from openai import AsyncOpenAI
from autogen_core import CancellationToken
import asyncio
from autogen_ext.agents.openai import OpenAIAssistantAgent
from autogen_agentchat.messages import TextMessage
import logging
from colorama import Fore
import inspect

logging.basicConfig(level=logging.ERROR)
logging.getLogger("autogen_core").setLevel(logging.DEBUG)

async def not_found(message:str, cancellation_token:CancellationToken) -> str:
    frame = inspect.currentframe()
    args = frame.f_back.f_locals if frame and frame.f_back else {}
    print(Fore.RED, "Not found called!", message, Fore.RESET)
    print(Fore.YELLOW, "Function arguments:", args, Fore.RESET)
    return "haha! I don't know the answer to that question."

async def example():
    cancellation_token = CancellationToken()

    # Create an OpenAI client
    client = AsyncOpenAI()

    # Create an assistant with code interpreter
    assistant = OpenAIAssistantAgent(
     client=client,
        name="asst_nmU99iYXVcWKonP2kM6nBjtr",
        description="",
        model="gpt-4o-mini",
        instructions="",
        assistant_id="asst_nmU99iYXVcWKonP2kM6nBjtr",
        # thread_id="thread_6D5PoyY1B94JoGGXt2TqpVWe",
        tools=[not_found]
    )

    async for message in assistant.run_stream(task="What is a task?"):
        print(Fore.GREEN, message)



asyncio.run(example())