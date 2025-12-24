# Smart Document Slack Bot that answers questions from documents!

A Slack bot built with FastAPI and Python that responds to messages and slash commands using OpenAI's Assistant API. Includes security verification for Slack requests.

The bot converts OpenAI's markdown responses to Slack-formatted messages for better readability.

For detailed technical information, see [Design Documentation](Design.md).

## Features

- `/ping` command that responds with "Pong! 🏓" (ephemeral message)
- Responds to direct messages using OpenAI Assistant
- Responds to channel messages when mentioned
- Shows typing indicators while processing requests
- Request signature verification for Slack messages
- Configurable logging levels per environment
- HMAC-based request verification
- Replay attack prevention
- OpenAI Assistant integration for document Q&A
- Markdown to Slack message formatting
- Persistent storage for OpenAI files and Slack threads
- Automatic cleanup of old files and threads (30-day retention)
- Asynchronous database operations
- Structured logging with module-specific loggers
- Graceful shutdown handling
- Development and production mode support
- Type-safe implementation throughout
- Comprehensive error handling and logging
- Progressive user feedback during processing
- Error reporting system with JIRA integration
- Interactive message components using Block Kit
- User-friendly error reporting interface
- Automatic JIRA ticket creation for reported issues
- Real-name user attribution in error reports

## Setup

1. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Create a `.env` file with required configuration:
   ```env
   SLACK_BOT_TOKEN=xoxb-your-bot-token
   SLACK_SIGNING_SECRET=your-slack-signing-secret
   APP_LOG_LEVEL=DEBUG
   OPENAI_API_KEY=your-openai-api-key
   OPENAI_ASSISTANT_ID=your-assistant-id
   JIRA_SERVER=your-jira-server-url
   JIRA_USER=your-jira-username
   JIRA_API_TOKEN=your-jira-api-token
   JIRA_PROJECT=your-project-key
   DATABASE_URL=sqlite:///data/smart_document_slack_bot_dev.db
   ```

4. Run the application:
   ```bash
   python app.py
   ```

## Environment Variables

- `SLACK_BOT_TOKEN`: Your Slack Bot User OAuth Token
- `SLACK_SIGNING_SECRET`: Your Slack App Signing Secret (for request verification)
- `APP_LOG_LEVEL`: Logging level for the application (defaults to DEBUG)
- `OPENAI_API_KEY`: Your OpenAI API key
- `OPENAI_ASSISTANT_ID`: ID of your OpenAI Assistant
- `JIRA_SERVER`: Your JIRA server URL
- `JIRA_USER`: Your JIRA username
- `JIRA_API_TOKEN`: Your JIRA API token
- `JIRA_PROJECT`: Your JIRA project key

## Database

The application uses SQLite with Tortoise ORM for:
- Tracking uploaded OpenAI files
- Managing Slack thread persistence
- Automatic cleanup of old data
- 30-day retention policy for files and threads
- Asynchronous operations
- Exception handling
- Automatic schema generation

## API Endpoints

- `GET /ping`: Health check endpoint, returns "pong"
- `POST /slack/events`: Handles Slack events (messages, mentions)
  - Requires Slack signature verification
  - Handles message.im and app_mention events
  - Prevents replay attacks
  - Shows typing indicators during processing
- `POST /slack/commands`: Handles Slack slash commands
  - Requires Slack signature verification
  - Currently supports `/ping` command
  - Returns ephemeral responses
- `POST /slack/interactivity`: Handles interactive components
  - Processes button clicks and menu selections
  - Supports future interactive features

## API Documentation

The application provides interactive API documentation through FastAPI:

- **Swagger UI**: Access interactive API documentation at `http://your-domain:8000/docs`
  - Test endpoints directly from the browser
  - View request/response schemas
  - Try out API calls

- **ReDoc**: View alternative API documentation at `http://your-domain:8000/redoc`
  - More detailed schema information
  - Better for larger APIs
  - Easier to read

Both documentation endpoints are automatically generated from the code and always up-to-date.

## Slack App Configuration

1. Create a new Slack App at https://api.slack.com/apps
2. Add the following Bot Token Scopes:
      - app_mentions:read
      - channels:history
      - channels:read
      - chat:write
      - chat:write.public
      - commands
      - files:read
      - groups:history
      - groups:read
      - im:history
      - im:read
      - im:write
      - users:read
      - users:read.email
      - team:read
3. Install the app to your workspace
4. Copy the Bot User OAuth Token to your `.env` file as `SLACK_BOT_TOKEN`
5. Copy the Signing Secret to your `.env` file as `SLACK_SIGNING_SECRET`
6. Enable Event Subscriptions and subscribe to:
      - app_mention
      - message.channels
      - message.groups
      - message.im
7. Add Slash Commands:
   - Command: `/ping`
   - Request URL: `https://your-domain/slack/commands`
   - Description: "Ping test"

8. Add Interactivity:
   - Request URL: `https://your-domain/slack/interactivity`

## JIRA Configuration

1. Set up JIRA environment variables in your `.env` file:
   ```env
   JIRA_SERVER=your-jira-server-url
   JIRA_USER=your-jira-username
   JIRA_API_TOKEN=your-jira-api-token
   JIRA_PROJECT=your-project-key
   ```

2. Ensure your JIRA project is configured to accept:
   - Bug issue type
   - Custom labels (slack-smart-document-bot)
   - External user references

## Interactive Components

The bot supports interactive message components:

1. **Error Reporting Button**
   - Available on every bot response
   - Opens a modal for detailed error description
   - Automatically creates JIRA tickets
   - Links errors back to original conversations
   - Includes user attribution

2. **Error Report Modal**
   - Multi-line text input for error details
   - Preserves conversation context
   - User-friendly interface
   - Real-time submission feedback

3. **JIRA Integration**
   - Automatic ticket creation
   - Structured ticket format
   - Includes:
     - Error description
     - Original question
     - Bot's answer
     - Reporter's name
     - Slack thread reference

## OpenAI Configuration

1. Create an OpenAI account and get your API key
2. Create an Assistant in OpenAI platform
3. Copy the Assistant ID to your `.env` file as `OPENAI_ASSISTANT_ID`
4. Copy your API key to your `.env` file as `OPENAI_API_KEY`

## Security

The application implements Slack's request verification:
- Verifies request signatures using HMAC-SHA256
- Prevents replay attacks by checking timestamp (5-minute window)
- Validates all incoming Slack requests
- Returns 401 for invalid signatures
- Uses constant-time comparison for signature verification

## Logging

The application uses Python's logging module with the following features:
- Separate log levels for the application and third-party libraries
- Configurable through APP_LOG_LEVEL environment variable
- Console output with timestamp, module name, and log level
- Debug logging available for detailed troubleshooting
- Structured logging for security events
- Module-specific loggers (api, events, commands, security, llm)
- Configurable through APP_LOG_LEVEL environment variable
- Module-specific loggers for different components
- Structured logging for debugging and monitoring
- Efficient formatting using %s placeholders
- Performance-optimized logging patterns

## Docker

### Build
Build the Docker image:
```bash
docker build -t sg-slack-bot .
```

### Run
Run the container with your environment variables:
```bash
docker run -p 8000:8000 \
  --env-file ./.env \
  sg-slack-bot
```

The container requires these environment variables stored in the .env file:
- `SLACK_BOT_TOKEN`: Your Slack Bot User OAuth Token
- `SLACK_SIGNING_SECRET`: Your Slack App Signing Secret
- `APP_LOG_LEVEL`: (Optional) Logging level, defaults to DEBUG
- `OPENAI_API_KEY`: Your OpenAI API key
- `OPENAI_ASSISTANT_ID`: Your OpenAI Assistant ID
- `DATABASE_URL`: SQLITE3 path sqlite:///data/smart_document_slack_bot.db

### Development with Docker
For development, you can mount the code directory to see changes without rebuilding:
```bash
docker run -p 8000:8000 \
  --env-file ./.env \
  -v $(pwd):/app \
  sg-slack-bot
```

## Moving to production
### Save the Docker Image
```bash
docker save -o slack-bot.tar sg-slack-bot
```

### Copy the Files to the remote server
```bash 
scp slack-bot.tar docker-compose.yml prod.env  ubuntu@13.126.44.3:/home/ubuntu/
```
### On the Remote Server: Load the Docker Image 
```bash
docker load -i slack-bot.tar
```
### Start the application
```bash
docker-compose up -d
```

## Development Notes

- Python 3.12 or higher required
- Uses FastAPI's automatic reload in development
- Unbuffered Python output in Docker for real-time logs
- Includes .dockerignore to optimize builds
- Type hints used throughout the codebase
- Comprehensive error handling and logging
- Modular design for easy extension
- Asynchronous message processing
- Progress indicators for long-running operations
- Automatic markdown to Slack format conversion
- Support for development and production modes
- Graceful shutdown handling
- Automatic database cleanup
- Structured logging with module-specific loggers

## Requirements

- Python 3.12 or higher
- Docker for containerized deployment
- Slack App with appropriate permissions
- OpenAI account with API access