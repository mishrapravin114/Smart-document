import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY")
)

def test_openai_vector_store_response():
    vector_store_id = os.getenv("VECTOR_STORE_ID")
    
    if not vector_store_id:
        print("Error: VECTOR_STORE_ID not found in environment variables")
        return
    
    try:
        # Create a conversation
        conversation = client.conversations.create()
        
        print("=== Conversation Created ===")
        print(f"Conversation ID: {conversation.id}")
        print(f"Object: {conversation.object}")
        print(f"Created at: {conversation.created_at}")
        print(f"Metadata: {conversation.metadata}")
        print()
        
        # First response - initial question
        response = client.responses.create(
            model="gpt-4.1-mini",
            input=[{"role": "user", "content": "List your source documents"}],
            conversation=conversation.id,
            tools=[{
                "type": "file_search",
                "vector_store_ids": [vector_store_id]
            }]
        )
        
        print("=" * 50)
        print("OpenAI Response with Vector Store")
        print("=" * 50)
        
        # Extract response metadata
        print(f"Response ID: {response.id}")
        print(f"Model: {response.model}")
        print(f"Status: {response.status}")
        
        # Display token usage
        if hasattr(response, 'usage'):
            print(f"\nToken Usage:")
            print(f"  Input tokens: {response.usage.input_tokens}")
            print(f"  Output tokens: {response.usage.output_tokens}")
            print(f"  Total tokens: {response.usage.total_tokens}")
        
        # Process file search tool calls
        file_search_calls = [output for output in response.output if output.type == 'file_search_call']
        if file_search_calls:
            print(f"\nFile Search Queries:")
            for call in file_search_calls:
                if hasattr(call, 'queries'):
                    for query in call.queries:
                        print(f"  - {query}")
        
        # Extract and display the main response message
        messages = [output for output in response.output if output.type == 'message']
        if messages:
            message = messages[0]
            if hasattr(message, 'content') and message.content:
                content = message.content[0]
                if hasattr(content, 'text'):
                    print(f"\nResponse Text:")
                    print(f"{content.text}")
                
                # Display file citations if available
                if hasattr(content, 'annotations') and content.annotations:
                    print(f"\nSource Documents Found:")
                    for i, annotation in enumerate(content.annotations, 1):
                        if hasattr(annotation, 'filename') and hasattr(annotation, 'file_id'):
                            print(f"  {i}. {annotation.filename} (ID: {annotation.file_id})")
        
        print("\n" + "=" * 50)
        
        # Second response - follow-up question
        follow_up_response = client.responses.create(
            model="gpt-4.1-mini",
            input=[{"role": "user", "content": "What is the first document that you have listed?"}],
            conversation=conversation.id,
            tools=[{
                "type": "file_search",
                "vector_store_ids": [vector_store_id]
            }]
        )
        
        print("=" * 50)
        print("Follow-up Response")
        print("=" * 50)
        
        # Extract response metadata for follow-up
        print(f"Response ID: {follow_up_response.id}")
        print(f"Model: {follow_up_response.model}")
        print(f"Status: {follow_up_response.status}")
        
        # Display token usage for follow-up
        if hasattr(follow_up_response, 'usage'):
            print(f"\nToken Usage:")
            print(f"  Input tokens: {follow_up_response.usage.input_tokens}")
            print(f"  Output tokens: {follow_up_response.usage.output_tokens}")
            print(f"  Total tokens: {follow_up_response.usage.total_tokens}")
        
        # Process file search tool calls for follow-up
        follow_up_file_search_calls = [output for output in follow_up_response.output if output.type == 'file_search_call']
        if follow_up_file_search_calls:
            print(f"\nFile Search Queries:")
            for call in follow_up_file_search_calls:
                if hasattr(call, 'queries'):
                    for query in call.queries:
                        print(f"  - {query}")
        
        # Extract and display the follow-up response message
        follow_up_messages = [output for output in follow_up_response.output if output.type == 'message']
        if follow_up_messages:
            message = follow_up_messages[0]
            if hasattr(message, 'content') and message.content:
                content = message.content[0]
                if hasattr(content, 'text'):
                    print(f"\nFollow-up Response Text:")
                    print(f"{content.text}")
                
                # Display file citations if available for follow-up
                if hasattr(content, 'annotations') and content.annotations:
                    print(f"\nSource Documents Referenced:")
                    for i, annotation in enumerate(content.annotations, 1):
                        if hasattr(annotation, 'filename') and hasattr(annotation, 'file_id'):
                            print(f"  {i}. {annotation.filename} (ID: {annotation.file_id})")
        
        print("\n" + "=" * 50)
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_openai_vector_store_response()