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
        response = client.responses.create(
            model="gpt-4.1-mini",
            input="List your source documents",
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
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_openai_vector_store_response()