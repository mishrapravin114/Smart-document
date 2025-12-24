import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY")
)

def test_openai_response():
    try:
        response = client.responses.create(
            model="gpt-4o-mini",
            input=[{"role": "user", "content": "Which is the largest lake in the world?"}]
        )
        
        print("=" * 50)
        print("OpenAI Response")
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
        
        # Extract and display the main response message
        messages = [output for output in response.output if output.type == 'message']
        if messages:
            message = messages[0]
            if hasattr(message, 'content') and message.content:
                content = message.content[0]
                if hasattr(content, 'text'):
                    print(f"\nResponse Text:")
                    print(f"{content.text}")
        
        print("\n" + "=" * 50)
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_openai_response()