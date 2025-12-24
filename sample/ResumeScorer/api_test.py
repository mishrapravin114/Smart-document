import requests
import os
import json
import time
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Check for API key in environment variables
if "LLMC_API_KEY" not in os.environ:
    raise ValueError("LLMC_API_KEY environment variable not found. Please set your API key in the .env file or environment variables.")
# API endpoint URL for this flow
url = "https://api.llmcontrols.ai/api/v1/run/f1a5ef6b-ba47-4ea4-a94c-58206d47b8b9?sync=false"

# Load token configuration from JSON file
try:
    with open('token_config.json', 'r') as token_file:
        token_config = json.load(token_file)
except FileNotFoundError:
    raise FileNotFoundError("token_config.json file not found. Please create this file with your token configuration.")
except json.JSONDecodeError:
    raise ValueError("Invalid JSON format in token_config.json file.")

# Request payload configuration
payload = {
    "sync": False,
    "input_value": "hello world!",  # The input value to be processed by the flow
    "output_type": "text",  # Specifies the expected output format
    "input_type": "text",
    # Additional input fields from Text Input components
    "TextInput-lK5s3": {
        "value": json.dumps(token_config),
        "output_type": "text",
        "input_type": "text"
    }
}

# Request headers
headers = {
    "Content-Type": "application/json",
    "x-api-key": os.environ["LLMC_API_KEY"]  # Authentication key from environment variable
}

try:
    # Make the API request with SSL verification disabled (temporary fix)
    response = requests.post(url, json=payload, headers=headers)
    response.raise_for_status()  # Raise an exception for HTTP errors
    
    # Process the response
    data = response.json()
    print("Initial Response:", json.dumps(data, indent=2))
    
    # Extract task_id and task_url for polling
    task_id = data.get('task_id')
    task_url = data.get('task_url')
    
    if not task_id or not task_url:
        print("Error: No task_id or task_url in response")
        exit(1)
    
    print(f"Task ID: {task_id}")
    print(f"Polling URL: {task_url}")
    print("Starting to poll for status...")
    
    # Poll for status every 3 seconds
    while True:
        time.sleep(3)  # Wait 3 seconds before next poll
        
        try:
            poll_response = requests.get(task_url, headers=headers)
            poll_response.raise_for_status()
            poll_data = poll_response.json()
            
            status = poll_data.get('status')
            print(f"Status: {status}")
            
            if status == "COMPLETED":
                print("Task completed successfully!")
                print("Final Result:", json.dumps(poll_data.get('result'), indent=2))
                break
            elif status == "FAILED":
                print("Task failed!")
                print("Error:", poll_data.get('error'))
                break
            elif status == "RUNNING":
                print("Task still running...")
            else:
                print(f"Unknown status: {status}")
                
        except requests.exceptions.RequestException as e:
            print(f"Error polling status: {e}")
            break
        except json.JSONDecodeError as e:
            print(f"Error decoding poll response: {e}")
            break
    
except requests.exceptions.RequestException as e:
    print("Error making request:", e)
except json.JSONDecodeError as e:
    print("Error decoding response:", e)