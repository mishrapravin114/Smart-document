from langchain_openai import ChatOpenAI
from browser_use import Agent
import asyncio
from dotenv import load_dotenv
from prompt import get_prompt
load_dotenv(override=True)

async def main():
    agent = Agent(
        task=get_prompt(),
        llm=ChatOpenAI(model="gpt-4o-mini"),
    )
    result = await agent.run()
    print(result)
    if False:
        print(result.urls())              # List of visited URLs  
        print(result.screenshots())       # List of screenshot paths
        print(result.action_names())      # Names of executed actions
        print(result.extracted_content()) # Content extracted during execution
        print(result.errors())           # Any errors that occurred
        print(result.model_actions())     # All actions with their parameter


asyncio.run(main())