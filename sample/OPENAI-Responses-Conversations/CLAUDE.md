# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Environment Setup

This is a Python project that tests OpenAI's Responses, Conversations, and Prompts APIs, which are designed to replace the Assistants API. These new APIs provide more direct control over conversations and responses while maintaining compatibility with vector stores and file search capabilities. Dependencies are managed via `requirements.txt`:

```bash
pip install -r requirements.txt
```

Required environment variables (copy from `sample.env` to `.env`):
- `OPENAI_API_KEY`: Your OpenAI API key (replace with actual key)
- `VECTOR_STORE_ID`: OpenAI vector store ID for file search functionality (pre-configured with working instance)
- `PROMPT_ID`: OpenAI prompt ID for prompt testing (pre-configured with working instance, only for openai-prompt.py)

The `sample.env` contains actual working instances from the "Dev- Smart Document" OpenAI project:
- Vector Store: `vs_67b1cec44f288191b8e70caf8f65ded7`
- Prompt: `pmpt_68ae81821edc8190ba9a42cfedbb28ca0b38e65e0bbb574e`

These can be used directly for testing without creating your own instances.

## Running Tests

Execute individual test files directly:

```bash
python openai-response-api-test.py              # Basic OpenAI Responses API test
python openai-response-with-vector-store-test.py # Single response with vector store file search test  
python openai-conversations-test.py             # Multi-turn conversation with vector store test
python openai-prompt.py                         # Conversation with prompt testing
```

## Code Architecture

This repository contains four main test scripts that demonstrate different OpenAI API capabilities:

### Core Components

- **openai-response-api-test.py**: Basic response using `client.responses.create()` - simplest implementation
- **openai-response-with-vector-store-test.py**: Single response with vector store file search using `client.responses.create()`  
- **openai-conversations-test.py**: Multi-turn conversation with vector store integration using `client.conversations.create()` and `client.responses.create()`
- **openai-prompt.py**: Conversation with prompt integration using `client.conversations.create()` and `client.responses.create()` with prompts

### API Usage Patterns

All scripts follow the same structure:
1. Load environment variables using `python-dotenv`
2. Initialize OpenAI client with API key
3. Make API calls with comprehensive error handling
4. Parse and display response metadata, content, and file citations
5. Extract structured response output by type filtering

### Progressive Complexity Architecture

The scripts demonstrate increasing API complexity:

1. **Basic Response** (openai-response-api-test.py):
   - Single `client.responses.create()` call
   - Simple message input/output parsing
   - Token usage tracking

2. **Vector Store Integration** (openai-response-with-vector-store-test.py):
   - Adds file search tools with vector store
   - Extracts `file_search_call` outputs for search queries
   - Handles file annotations and citations

3. **Conversation Context** (openai-conversations-test.py):
   - Creates persistent conversation with `client.conversations.create()`
   - Demonstrates multi-turn interactions with context retention
   - Shows how follow-up questions reference previous conversation state

4. **Prompt Integration** (openai-prompt.py):
   - Uses `prompt={"id": prompt_id}` parameter
   - Demonstrates structured prompt-based conversations
   - Shows context retention across prompt-guided interactions

### Response Structure Handling

All tests use consistent response parsing patterns based on the OpenAI API's structured output format:

```python
# Extract different output types from response.output array
messages = [output for output in response.output if output.type == 'message']
file_search_calls = [output for output in response.output if output.type == 'file_search_call']
```

Key parsing patterns:
- Extract `file_search_call` outputs for search queries (vector store tests)
- Process `message` outputs for response content via `message.content[0].text`
- Handle `annotations` for file citations and references (vector store tests)
- Display token usage statistics from `response.usage`
- Parse the structured `response.output` array to find different output types using list comprehensions

The response structure differs between basic responses and vector store responses - vector store responses include additional `file_search_call` outputs and annotations within message content.

### Error Handling Patterns

Each script implements robust error handling:
- Environment variable validation before API calls
- Try-catch blocks around all API operations
- Graceful degradation when optional components are missing
- Detailed error messages for troubleshooting

### Model Selection Strategy

Scripts use different models based on capability requirements:
- `gpt-4o-mini`: Basic responses (openai-response-api-test.py)
- `gpt-4.1-mini`: Vector store and conversation APIs (other scripts)