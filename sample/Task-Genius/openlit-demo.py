from openai import OpenAI
import openlit 
import pprint

openlit.init(otlp_endpoint="http://127.0.0.1:4318")
# Open Dashboard at http://127.0.0.1:3000/dashboard
# Email: user@openlit.io
# Password: openlituser

client = OpenAI()

chat_completion = client.chat.completions.create(
    messages=[
        {
            "role": "user",
            "content": "What is LLM Observability?",
        }
    ],
    model="gpt-3.5-turbo",
)

pprint.pprint(chat_completion.model_dump())