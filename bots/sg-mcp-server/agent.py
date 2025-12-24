from agents import Agent, Runner, FileSearchTool
from dotenv import load_dotenv
import os

load_dotenv(override=True)

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

agent = Agent(name="Assistant", instructions="You are a helpful assistant. Quote your document sources", 
              tools=[
                      FileSearchTool(max_num_results=3, vector_store_ids=["vs_67b1cec44f288191b8e70caf8f65ded7"])
                      ])

result = Runner.run_sync(agent, "Explain what is LPR and list the features supported.")
print(result.final_output)

