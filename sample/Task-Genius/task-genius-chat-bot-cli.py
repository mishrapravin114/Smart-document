from message_utils import print_messages

from openai import OpenAI

client = OpenAI()


def handle_tool_call(client, thread_id, run):
    tool_calls = run.required_action.submit_tool_outputs.tool_calls
    tool_outputs = []
    
    for tool_call in tool_calls:
        # Print tool call details
        print(f"\nTool Call Details:")
        print(f"Function: {tool_call.function.name}")
        print(f"Arguments: {tool_call.function.arguments}")
        
        if tool_call.function.name == "not_found":
            print("Not found function was called!")
            
            # Return a standard response for not found items
            tool_outputs.append({
                "tool_call_id": tool_call.id,
                "output": "OK"
            })
    
    # Submit all tool outputs back to the assistant
    run = client.beta.threads.runs.submit_tool_outputs(
        thread_id=thread_id,
        run_id=run.id,
        tool_outputs=tool_outputs
    )
    
    # Wait for the run to complete after submitting tool outputs
    run = client.beta.threads.runs.retrieve(thread_id=thread_id, run_id=run.id)
    while run.status != 'completed':
        run = client.beta.threads.runs.retrieve(thread_id=thread_id, run_id=run.id)
    return run

def main():
    ASSISTANT_ID = "asst_nmU99iYXVcWKonP2kM6nBjtr"
    
    # Set to None to create a new thread. Pleas ensure to save the thread_id printed on the console
    THREAD_ID = "thread_6D5PoyY1B94JoGGXt2TqpVWe" 
    
    # Set to None to just print the messages already stored in the thread
    MESSAGE =   None # "How is the weather in San Francisco?"  # "What is a task and how do I create one?" 
   
    if THREAD_ID:
        thread_id = THREAD_ID
    else:
        thread = client.beta.threads.create()
        thread_id = thread.id
        print(f"New thread created with ID: {thread_id}")   

    if MESSAGE:
        message = client.beta.threads.messages.create(thread_id=thread_id, role="user", content=MESSAGE)
        run = client.beta.threads.runs.create_and_poll(thread_id=thread_id, assistant_id=ASSISTANT_ID)
        
        if run.status == 'requires_action':
            run = handle_tool_call(client, thread_id, run)

        if run.status != 'completed':
            print("Run failed", run.status)
    
    messages = client.beta.threads.messages.list(thread_id=thread_id)
    print_messages(messages)

if __name__ == "__main__":
    main()