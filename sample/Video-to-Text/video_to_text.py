import asyncio
from autogen_agentchat.ui import Console
from autogen_agentchat.conditions import TextMentionTermination
from autogen_agentchat.teams import RoundRobinGroupChat
from autogen_ext.models.openai import OpenAIChatCompletionClient
from autogen_ext.agents.video_surfer import VideoSurfer
import logging

from autogen_core import TRACE_LOGGER_NAME

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(TRACE_LOGGER_NAME)
logger.setLevel(logging.INFO)

async def main() -> None:
    """
    Main function to run the video agent.
    """
    ollama_client = OpenAIChatCompletionClient(
        model="llama3.2:1b",
        base_url="http://localhost:11434/v1",
        api_key="placeholder",
        model_info={
            "vision": True,
            "function_calling": True,
            "json_output": True,
            "family": "unknown",
        },
    )
    
    openai_client = OpenAIChatCompletionClient(model="gpt-4o-mini")
    video_agent = VideoSurfer(
        name="VideoSurfer",
        model_client=openai_client
     )

    # Define termination condition
    termination = TextMentionTermination("TERMINATE")

    # Define a team
    agent_team = RoundRobinGroupChat([video_agent], termination_condition=termination)

    # Run the team and stream messages to the console
    stream = agent_team.run_stream(task="Write an user manual with instructions to perform the task from the provided video.mp4")
    await Console(stream, output_stats=True)

asyncio.run(main())