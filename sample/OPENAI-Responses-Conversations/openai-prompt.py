import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY")
)

def test_openai_prompt_with_conversations():
    prompt_id = os.getenv("PROMPT_ID")
    
    if not prompt_id:
        print("Error: PROMPT_ID not found in environment variables")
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
        
        # First prompt - camera types question
        response = client.responses.create(
            model="gpt-4.1-mini",
            input=[{"role": "user", "content": "What camera types are supported?"}],
            conversation=conversation.id,
            prompt={"id": prompt_id}
        )
        
        print("=" * 60)
        print("First Prompt Response: Camera Types")
        print("=" * 60)
        
        # Extract response metadata
        print(f"Response ID: {response.id}")
        print(f"Model: {response.model}")
        print(f"Status: {response.status}")
        print(f"Prompt ID: {prompt_id}")
        
        # Display token usage
        if hasattr(response, 'usage'):
            print(f"\nToken Usage:")
            print(f"  Input tokens: {response.usage.input_tokens}")
            print(f"  Output tokens: {response.usage.output_tokens}")
            print(f"  Total tokens: {response.usage.total_tokens}")
        
        # Process response output
        print(f"\nResponse Output Types:")
        for output in response.output:
            print(f"  - {output.type}")
        
        # Extract and display the main response message
        messages = [output for output in response.output if output.type == 'message']
        if messages:
            message = messages[0]
            if hasattr(message, 'content') and message.content:
                content = message.content[0]
                if hasattr(content, 'text'):
                    print(f"\nResponse Text:")
                    print(f"{content.text}")
                
                # Display annotations if available
                if hasattr(content, 'annotations') and content.annotations:
                    print(f"\nAnnotations Found:")
                    for i, annotation in enumerate(content.annotations, 1):
                        print(f"  {i}. {annotation}")
        
        print("\n" + "=" * 60)
        
        # Second prompt - vendors question
        follow_up_response = client.responses.create(
            model="gpt-4.1-mini",
            input=[{"role": "user", "content": "Which vendors are supported in the first type?"}],
            conversation=conversation.id,
            prompt={"id": prompt_id}
        )
        
        print("=" * 60)
        print("Second Prompt Response: Vendors for First Camera Type")
        print("=" * 60)
        
        # Extract response metadata for follow-up
        print(f"Response ID: {follow_up_response.id}")
        print(f"Model: {follow_up_response.model}")
        print(f"Status: {follow_up_response.status}")
        print(f"Prompt ID: {prompt_id}")
        
        # Display token usage for follow-up
        if hasattr(follow_up_response, 'usage'):
            print(f"\nToken Usage:")
            print(f"  Input tokens: {follow_up_response.usage.input_tokens}")
            print(f"  Output tokens: {follow_up_response.usage.output_tokens}")
            print(f"  Total tokens: {follow_up_response.usage.total_tokens}")
        
        # Process follow-up response output
        print(f"\nFollow-up Response Output Types:")
        for output in follow_up_response.output:
            print(f"  - {output.type}")
        
        # Extract and display the follow-up response message
        follow_up_messages = [output for output in follow_up_response.output if output.type == 'message']
        if follow_up_messages:
            message = follow_up_messages[0]
            if hasattr(message, 'content') and message.content:
                content = message.content[0]
                if hasattr(content, 'text'):
                    print(f"\nFollow-up Response Text:")
                    print(f"{content.text}")
                
                # Display annotations if available for follow-up
                if hasattr(content, 'annotations') and content.annotations:
                    print(f"\nAnnotations Referenced:")
                    for i, annotation in enumerate(content.annotations, 1):
                        print(f"  {i}. {annotation}")
        
        print("\n" + "=" * 60)
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_openai_prompt_with_conversations()