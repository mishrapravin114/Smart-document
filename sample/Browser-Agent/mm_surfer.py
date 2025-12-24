import asyncio
from dotenv import load_dotenv
import os
import asyncio
from autogen_ext.agents.web_surfer import MultimodalWebSurfer
from autogen_ext.models.openai import OpenAIChatCompletionClient
from autogen_agentchat.ui import Console
from autogen_agentchat.teams import RoundRobinGroupChat
from prompt import get_prompt
from colorama import Fore, Style
async def main():
    web_surfer_agent = None
    try:
        print(os.getenv("OPENAI_API_KEY"))
        # Define an agent
        web_surfer_agent = MultimodalWebSurfer(
            name="MultimodalWebSurfer",
            model_client=OpenAIChatCompletionClient(model="gpt-4o-mini", temperature=0.0),
            start_page=os.getenv("START_PAGE"),
            animate_actions=True,
            to_save_screenshots=True,
            headless=False,
            downloads_folder="./downloads",
            debug_dir="./debug",
        )

        # Define a team
        agent_team = RoundRobinGroupChat([web_surfer_agent], max_turns=10)

        # Run the team and stream messages to the console
        stream = agent_team.run_stream(task=get_prompt())
        await Console(stream, output_stats=True, no_inline_images=True)
        #async for item in stream:
        #    print(item)
    
    finally:
        # Ensure browser is closed even if an error occurs
        if web_surfer_agent:
            await web_surfer_agent.close()
            # Give some time for cleanup
            await asyncio.sleep(1)

if __name__ == "__main__":
    load_dotenv(override=True)
    print(Fore.GREEN + "Prompt:" +get_prompt() + Style.RESET_ALL)
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nShutting down gracefully...")
    except Exception as e:
        print(f"An error occurred: {e}")