from openai import OpenAI
import json
from colorama import Fore


def handle_not_found_event(client, thread_id, data):
    """Handles the 'not_found' function call by submitting the tool output and yielding the response."""
    required_action = data.required_action
    print(Fore.RED , required_action , Fore.RESET)
    if required_action and required_action.submit_tool_outputs:
        for tool_call in required_action.submit_tool_outputs.tool_calls:
            if tool_call.function.name == "not_found":
                function_args = json.loads(tool_call.function.arguments)
                not_found_message = function_args.get(
                    "message",
                    "I'm sorry, I can't find an answer related to Task Genius."
                )
                print("Returning", not_found_message)

                # Submit the tool output to acknowledge the function call
                updated_stream = client.beta.threads.runs.submit_tool_outputs(
                    thread_id=thread_id,
                    run_id=data.id,
                    stream=True,
                    tool_outputs=[
                        {
                            "tool_call_id": tool_call.id,
                            "output": json.dumps({
                                "message": not_found_message
                            })
                        }
                    ]
                )
                yield from process_stream(updated_stream, client, thread_id)
                
    return None, None

def report_usage(data):
    attributes = {
        "assistant_id": data.assistant_id,
        "thread_id": data.thread_id,
        "run_id": data.id,
        "model": data.model,
        "total_tokens": data.usage.total_tokens
    }
    print(Fore.CYAN + json.dumps(attributes) + Fore.RESET)

def post_message_async(client, assistant_id, thread_id, message):
    client.beta.threads.messages.create(
        thread_id=thread_id, role="user", content=message)
    with client.beta.threads.runs.stream(thread_id=thread_id, assistant_id=assistant_id) as stream:
       yield from process_stream(stream, client, thread_id)
 

def process_stream(stream, client, thread_id):
    first_message = True
    for event in stream:
        print(Fore.YELLOW + event.event + Fore.RESET)
        if event.event == "thread.message.delta" and event.data.delta.content:
            if first_message:
                print(Fore.GREEN + "First message" + Fore.RESET)
                first_message = False
            text = event.data.delta.content[0].text.value
            yield text

        if event.event == "thread.run.requires_action" and event.data.required_action:
            yield from handle_not_found_event(client, thread_id, event.data)
                    
        if event.event == "thread.run.completed":
            print(Fore.GREEN + "Run completed" + Fore.RESET)
            print(Fore.CYAN, event, Fore.RESET)
            report_usage(event.data)
            yield None
    
def main():
   client = OpenAI()
   ASSISTANT_ID = "asst_nmU99iYXVcWKonP2kM6nBjtr"
   THREAD_ID = "thread_fbeE9zpbHJ6bLY0YTIjB0SCD"
   message = "What is a task?"

   stream = post_message_async(client, ASSISTANT_ID, THREAD_ID, message)
   for chunk in stream:
        print(chunk)

if __name__ == "__main__":
    main()
