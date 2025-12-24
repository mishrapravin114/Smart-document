# OpenAI API Test Suite

This repository contains comprehensive test scripts for OpenAI's Responses and Conversations APIs, which are designed to replace the Assistants API. These tools provide chat completions, vector store file search, and conversation management capabilities.

## Prerequisites

- Python 3.7 or higher
- OpenAI API key
- (Optional) OpenAI Vector Store ID for file search tests
- (Optional) OpenAI Prompt ID for prompt tests

## Installation

1. **Clone or navigate to the repository:**
   ```bash
   cd OPENAI-Responses-Conversations
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables:**
   
   Copy the sample environment file:
   ```bash
   cp sample.env .env
   ```
   
   Edit `.env` and replace the placeholder values:
   ```env
   OPENAI_API_KEY=your_actual_openai_api_key_here
   VECTOR_STORE_ID=vs_67b1cec44f288191b8e70caf8f65ded7
   PROMPT_ID=pmpt_68ae81821edc8190ba9a42cfedbb28ca0b38e65e0bbb574e
   ```

   **Note:** The `VECTOR_STORE_ID` and `PROMPT_ID` values above are actual working instances from the "Dev- Smart Document" project on OpenAI platform. You can use these IDs directly for testing, or replace them with your own if you prefer.

## Test Files Overview

### 1. openai-response-api-test.py
**Purpose:** Basic OpenAI Responses API test

**What it does:**
- Tests the Responses API using `gpt-4o-mini`
- Asks: "Which is the largest lake in the world?"
- Displays response metadata, token usage, and AI response

**Usage:**
```bash
python openai-response-api-test.py
```

**Expected Output:**
```
==================================================
OpenAI Response
==================================================
Response ID: resp_abc123...
Model: gpt-4o-mini
Status: completed

Token Usage:
  Input tokens: 15
  Output tokens: 85
  Total tokens: 100

Response Text:
The largest lake in the world by surface area is the Caspian Sea...

==================================================
```

---

### 2. openai-response-with-vector-store-test.py
**Purpose:** Single response with vector store file search

**What it does:**
- Uses OpenAI's Responses API with file search
- Connects to a vector store for document retrieval
- Asks: "List your source documents"
- Shows file search queries, response text, and source citations

**Prerequisites:** Requires `VECTOR_STORE_ID` in environment

**Usage:**
```bash
python openai-response-with-vector-store-test.py
```

**Expected Output:**
```
==================================================
OpenAI Response with Vector Store
==================================================
Response ID: resp_abc123...
Model: gpt-4.1-mini
Status: completed

Token Usage:
  Input tokens: 45
  Output tokens: 128
  Total tokens: 173

File Search Queries:
  - source documents
  - available files

Response Text:
Based on the documents in my knowledge base, I have access to...

Source Documents Found:
  1. document1.pdf (ID: file_xyz789...)
  2. document2.txt (ID: file_abc456...)
```

---

---

### 3. openai-conversations-test.py
**Purpose:** Multi-turn conversation with vector store integration

**What it does:**
- Creates a persistent conversation context
- Makes two sequential queries within the same conversation
- First query: "List your source documents"
- Follow-up query: "What is the first document that you have listed?"
- Demonstrates conversation continuity and context retention

**Prerequisites:** Requires `VECTOR_STORE_ID` in environment

**Usage:**
```bash
python openai-conversations-test.py
```

**Expected Output:**
```
=== Conversation Created ===
Conversation ID: conv_abc123...
Object: conversation
Created at: 1234567890
Metadata: None

==================================================
OpenAI Response with Vector Store
==================================================
Response ID: resp_def456...
[First response details...]

==================================================
Follow-up Response
==================================================
Response ID: resp_ghi789...
[Follow-up response details...]
```

---

### 4. openai-prompt.py
**Purpose:** Conversation with prompt integration

**What it does:**
- Creates a persistent conversation context with prompt guidance
- Uses prompt-based interactions within conversations
- Makes two sequential queries: camera types and vendor information
- Demonstrates how prompts structure conversation flow

**Prerequisites:** Requires `PROMPT_ID` in environment

**Usage:**
```bash
python openai-prompt.py
```

**Expected Output:**
```
=== Conversation Created ===
Conversation ID: conv_abc123...

==================================================
First Prompt Response: Camera Types
==================================================
Response ID: resp_def456...
Prompt ID: prompt_xyz789...
[Response details...]

==================================================
Second Prompt Response: Vendors for First Camera Type
==================================================
Response ID: resp_ghi012...
[Follow-up response details...]
```

## OpenAI Platform Context

This test suite uses actual OpenAI platform instances from the **"Dev- Smart Document"** project:

- **Vector Store**: [vs_67b1cec44f288191b8e70caf8f65ded7](https://platform.openai.com/storage/vector_stores/vs_67b1cec44f288191b8e70caf8f65ded7)
- **Prompt**: [pmpt_68ae81821edc8190ba9a42cfedbb28ca0b38e65e0bbb574e](https://platform.openai.com/chat/edit?prompt=pmpt_68ae81821edc8190ba9a42cfedbb28ca0b38e65e0bbb574e&version=3)
- **Project**: [https://platform.openai.com/chat](https://platform.openai.com/chat)

These are working instances you can use directly for testing the API functionality, eliminating the need to create your own vector stores and prompts.

## Configuration Details

### Environment Variables

| Variable | Required | Description | Example |
|----------|----------|-------------|---------|
| `OPENAI_API_KEY` | Yes | Your OpenAI API key | `sk-proj-...` |
| `VECTOR_STORE_ID` | For vector store tests | OpenAI vector store ID | `vs_67b1cec44f288191b8e70caf8f65ded7` |
| `PROMPT_ID` | For prompt tests | OpenAI prompt ID | `pmpt_68ae81821edc8190ba9a42cfedbb28ca0b38e65e0bbb574e` |

### Dependencies

The `requirements.txt` includes:
- `openai` - Official OpenAI Python client
- `python-dotenv` - Environment variable management

## API Features Demonstrated

### Responses API
- Basic text generation with structured output
- Vector store integration
- File search capabilities
- Structured response parsing
- Token usage tracking
- Response metadata extraction
- Designed to replace Assistants API functionality

### Conversations API
- Persistent conversation context
- Multi-turn interactions
- Context retention across messages
- Advanced file search integration
- Prompt integration for structured interactions

## Troubleshooting

### Common Issues

1. **Missing API Key:**
   ```
   Error: The api_key client option must be set...
   ```
   **Solution:** Ensure `OPENAI_API_KEY` is set in your `.env` file

2. **Vector Store ID Not Found:**
   ```
   Error: VECTOR_STORE_ID not found in environment variables
   ```
   **Solution:** Add `VECTOR_STORE_ID` to your `.env` file or skip vector store tests

3. **Prompt ID Not Found:**
   ```
   Error: PROMPT_ID not found in environment variables
   ```
   **Solution:** Add `PROMPT_ID` to your `.env` file or skip prompt tests

4. **Import Errors:**
   ```
   ModuleNotFoundError: No module named 'openai'
   ```
   **Solution:** Run `pip install -r requirements.txt`

5. **API Rate Limits:**
   ```
   Error: Rate limit exceeded
   ```
   **Solution:** Wait a moment and try again, or check your OpenAI usage limits

### Debugging Tips

- Check your API key validity at [OpenAI Platform](https://platform.openai.com/api-keys)
- Verify your account has sufficient credits
- Ensure vector store exists if using file search features
- Check the console output for detailed error messages

## Expected Costs

These tests make minimal API calls:
- Basic Responses API: ~$0.001 per run
- Vector store responses: ~$0.002-0.005 per run
- Conversation tests: ~$0.003-0.008 per run

## Next Steps

After running these tests successfully, you can:
1. Modify the prompts to test different queries
2. Experiment with different models (gpt-4, gpt-4-turbo, etc.)
3. Upload documents to create your own vector stores
4. Build more complex conversation flows
5. Integrate file search into your own applications

## Support

For OpenAI API issues, refer to:
- [OpenAI Documentation](https://platform.openai.com/docs)
- [OpenAI Community](https://community.openai.com)
- [API Status Page](https://status.openai.com)

## Migration from Assistants API

These Responses and Conversations APIs are designed to replace the Assistants API. For migration guidance, see: https://platform.openai.com/docs/assistants/migration