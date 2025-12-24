# Smart Document Slack Bot Design Document

## System Overview

The Smart Document Slack Bot is a FastAPI-based application that integrates Slack with OpenAI's Assistant API to provide document-based question answering capabilities. The system uses an event-driven architecture to handle Slack messages and commands asynchronously.

**Key Design Principles:**
- Separation of concerns (modular components)
- Fail-fast initialization
- Progressive user feedback
- Secure configuration management
- Comprehensive error handling
- Type safety throughout
- Asynchronous operations
- Graceful shutdown handling
- Structured logging
- Automatic resource cleanup

## Architecture

### High-Level Components

1. **FastAPI Application (app.py)**
   - Entry point for the application
   - Handles HTTP endpoints for Slack events and commands
   - Manages request routing and validation
   - Provides API documentation via Swagger and ReDoc
   - Handles application lifecycle events
   - Manages background tasks
   - Graceful shutdown support

2. **Slack Event Handler (slack_event_handler.py)**
   - Processes incoming Slack events
   - Manages message flow and bot responses
   - Handles direct messages and channel mentions
   - Shows typing indicators during processing
   - Converts markdown responses to Slack format
   - Supports interactive components
   - Progressive response updates

3. **LLM Assistant (llm_assistant.py)**
   - Interfaces with OpenAI's Assistant API
   - Processes responses asynchronously
   - Provides clean abstraction over OpenAI's API
   - Handles file attachments
   - Manages conversation threads
   - Error handling and retries

4. **Security Layer (security.py)**
   - Implements Slack request verification
   - Prevents replay attacks
   - Validates request signatures
   - Uses HMAC-SHA256 for verification
   - Constant-time comparisons
   - Environment validation

5. **Logging System (logger_config.py)**
   - Configurable logging levels
   - Module-specific loggers
   - Structured logging format
   - Console output formatting
   - Standardized logging across components
   - Consistent log message formatting using %s placeholders
   - Module-specific log categories (api, db, security, etc.)
   - Performance-optimized logging
   - Debug support for development

6. **Database Management (db.py)**
   - Tortoise ORM integration
   - Automatic schema generation
   - File and thread persistence
   - Automated cleanup system
   - 30-day retention policy
   - Asynchronous cleanup operations
   - OpenAI file management integration
   - Exception handling
   - Type-safe operations
   - Error report tracking
   - JIRA ticket references
   - User attribution storage

7. **Scheduler Handler (scheduler_handler.py)**
   - Manages background cleanup tasks
   - Configurable cleanup intervals
   - Development and production modes
   - Graceful shutdown support
   - Missed job handling
   - Asynchronous operation support

8. **Block Kit Builder (slack_blocks.py)**
   - Constructs interactive message layouts
   - Implements Block Kit components
   - Manages button actions
   - Handles error reporting UI
   - Maintains consistent message formatting
   - Type-safe block construction
   - Context preservation in buttons
   - User-friendly error forms
   - Real-time feedback components
   - Accessibility considerations
   - Mobile-responsive layouts

9. **JIRA Integration (jira_client.py)**
   - Manages JIRA ticket creation
   - Handles authentication
   - Structures ticket content
   - Maintains ticket references
   - Provides async operations
   - Error handling and retries
   - Type-safe API interactions
   - User mapping integration
   - Custom field support
   - Priority management
   - Label automation
   - Ticket linking

10. **Interactivity Handler (slack_interactivity_handler.py)**
    - Processes interactive components
    - Manages modal dialogs
    - Handles error reports
    - Routes user actions
    - Preserves conversation context
    - User information handling
    - Real-time feedback
    - Error validation
    - Rate limiting
    - User permissions
    - Thread management
    - Message updates

### Data Flow

```mermaid
sequenceDiagram
    participant Slack
    participant FastAPI
    participant Security
    participant EventHandler
    participant LLMAssistant
    participant OpenAI
    participant Database
    participant User
    participant InteractivityHandler
    participant BlockKit
    participant JIRAClient
    participant JIRA

    Slack->>FastAPI: Send Event/Command
    FastAPI->>Security: Verify Request
    Security->>FastAPI: Verification Result
    FastAPI->>EventHandler: Process Event
    EventHandler->>Slack: Send Typing Indicator
    EventHandler->>Database: Store Thread Mapping
    EventHandler->>LLMAssistant: Request Response
    LLMAssistant->>OpenAI: Query Assistant
    OpenAI->>LLMAssistant: Return Response
    LLMAssistant->>Database: Store File References
    LLMAssistant->>EventHandler: Formatted Response
    EventHandler->>Slack: Update Message

    User->>Slack: Click Error Report Button
    Slack->>InteractivityHandler: Send Action
    InteractivityHandler->>BlockKit: Request Modal
    BlockKit->>Slack: Display Modal
    User->>Slack: Submit Error Report
    Slack->>InteractivityHandler: Send Submission
    InteractivityHandler->>JIRAClient: Create Ticket
    JIRAClient->>JIRA: Submit Issue
    JIRA->>JIRAClient: Return Ticket Info
    JIRAClient->>InteractivityHandler: Return Reference
    InteractivityHandler->>Slack: Update Message
```

## Component Details

### 1. FastAPI Application

**Key Features:**
- Asynchronous request handling
- Automatic API documentation
- Request validation
- Error handling
- Health check endpoint

**Endpoints:**
- `GET /ping`: Health check
- `POST /slack/events`: Event subscription endpoint
- `POST /slack/commands`: Slash commands endpoint

### 2. Slack Event Handler

**Responsibilities:**
- Message filtering and routing
- Progress indication
- Response formatting
- Channel vs DM handling
- Bot mention detection
- Message loop prevention
- Progressive response updates

**Event Types:**
- Direct messages
- Channel mentions
- Slash commands
- Message updates

**Message Loop Prevention:**
- Ignores bot's own messages via bot_id check
- Skips messages with "bot_message" subtype
- Filters out message_changed events
- Only responds to direct mentions in channels
- Handles slash commands separately
- Uses asynchronous task creation to prevent blocking

```python
# Example checks from slack_event_handler.py
if (event.get("bot_id") or 
    event.get("subtype") in ["bot_message", "message_changed"]):
    return {"status": "ok"}

if channel_type in ["channel", "group"] and f"<@{BOT_ID}>" not in message_text:
    return {"status": "ok"}

# Send initial progress message
progress_message = client.chat_postMessage(
    channel=channel_id,
    text="⏳ Processing your request..."
)
# Update with final response
client.chat_update(
    channel=channel_id,
    ts=progress_message["ts"],
    text=convert_markdown_to_slack(response_text)
)
```

### 3. LLM Assistant

**Features:**
- OpenAI Assistant API integration
- Error handling and retry logic
- Markdown formatting
- Initialization Checks:
  ```python
  # Fail-fast environment validation
  OPENAI_ASSISTANT_ID = os.environ.get("OPENAI_ASSISTANT_ID")
  if not OPENAI_ASSISTANT_ID:
      raise ValueError("OPENAI_ASSISTANT_ID environment variable is not set")
  ```
- Model selection
- Response formatting

### 4. Security Layer

**Security Features:**
- Request timestamp validation
- Signature verification
- Constant-time comparisons
- Environment variable validation
- Error logging

**Protection Against:**
- Replay attacks
- Request forgery
- Timing attacks
- Invalid requests

### 5. Logging System

**Logging Levels:**
- DEBUG: Detailed debugging
- INFO: General information
- WARNING: Potential issues
- ERROR: Error conditions
- CRITICAL: Critical failures

**Log Categories:**
- API requests/responses
- Security events
- LLM interactions
- Bot operations
- System status
- Database operations
- Cleanup activities
- File management events

**Logging Best Practices:**
- Use of %s placeholders for efficient formatting
- Module-specific logger instances
- Consistent log level usage
- Structured error reporting
- Performance-optimized logging

### 6. Database Management

**Features:**
- Persistent storage for OpenAI files
- Slack thread tracking
- Automatic cleanup system
- Data retention policies

**Models:**
- FileEntry: Tracks uploaded files
- SlackThread: Maps Slack to OpenAI threads

**Cleanup System:**
- 30-day retention policy
- Automatic file deletion
- Thread cleanup
- Asynchronous operation
- Scheduled execution
- Logging of cleanup activities

### 7. Block Kit Builder

**Features:**
- Interactive message construction
- Button component management
- Modal dialog creation
- Context preservation
- Type-safe block building

**Block Types:**
- Section blocks for content
- Action blocks for buttons
- Divider blocks for layout
- Modal blocks for forms

**Context Handling:**
```python
# Example button value structure
{
    "question": "original question",
    "answer": "bot response",
    "channel_id": "channel",
    "thread_ts": "thread timestamp",
    "message_ts": "message timestamp"
}
```

### 8. JIRA Integration

**Features:**
- Asynchronous ticket creation
- Structured issue format
- Error handling
- Authentication management
- Type-safe operations

**Ticket Structure:**
```python
{
    "project": {"key": "PROJECT"},
    "summary": "Error Report",
    "description": """
        *Reported by:* User Name
        *Defect:* Description
        *User Question:* Original Question
        *Assistant Answer:* Bot Response
    """,
    "issuetype": {"name": "Bug"},
    "labels": ["slack-smart-document-bot"]
}
```

### 9. Interactivity Handler

**Features:**
- Modal management
- Action routing
- User info handling
- Context preservation
- Real-time updates

**Supported Actions:**
- Button clicks
- Modal submissions
- Form interactions
- Error reporting

**Error Report Flow:**
1. User clicks "Report Error" button
2. Modal opens with context
3. User submits description
4. JIRA ticket created
5. Original message updated
6. User notified of ticket

## Error Handling

1. **Application Errors**
   - Invalid requests
   - Missing configurations
   - API failures
   - Environment validation
   - Type mismatches
   - Connection failures
   - Initialization errors

2. **Slack Errors**
   - Rate limiting
   - Invalid tokens
   - API changes

3. **OpenAI Errors**
   - API failures
   - Rate limits
   - Invalid responses

4. **JIRA Errors**
   - Authentication failures
   - API limits
   - Project access issues
   - Invalid ticket types
   - Missing fields
   - User mapping failures
   - Custom field errors
   - Priority validation
   - Label conflicts
   - Ticket creation timeouts

5. **Interactive Component Errors**
   - Modal submission failures
   - Button action timeouts
   - Context preservation issues
   - User permission errors
   - Rate limit exceeded
   - Invalid payload formats
   - Missing required fields
   - Thread reference errors

## Future Improvements

1. **Features**
   - Message threading support
   - File attachment handling
   - Interactive components
   - Custom slash commands
   - Response streaming for long answers
   - Conversation history management
   - User context persistence
   - Custom response templates

2. **Technical**
   - Response caching
   - Rate limit handling
   - Metrics collection
   - Health monitoring

3. **Integration**
   - Multiple assistant support
   - Custom knowledge bases
   - User preference storage
   - Analytics integration

4. **Error Reporting**
   - Custom ticket templates
   - Priority assignment
   - Automated categorization
   - Error pattern detection
   - Bulk reporting
   - Status updates
   - Resolution tracking
   - User feedback collection
   - Error analytics dashboard
   - Automated response suggestions
   - Error trend analysis
   - Resolution time tracking
   - User satisfaction metrics

5. **JIRA Integration**
   - Custom field mapping
   - Workflow automation
   - Status synchronization
   - Comment threading
   - Attachment handling
   - Sprint integration
   - Epic linking
   - Story point estimation
   - Velocity tracking
   - Burndown charts

## Deployment

### Requirements
- Python 3.12+
- Docker
- Environment variables
- Slack App configuration
- OpenAI account
- JIRA account
- SSL certificate
- Monitoring tools
- Backup system
- CI/CD pipeline

### Production Deployment

The application uses a secure deployment approach:

1. **Environment File Location**
   - Environment file stored outside container: `./slack-bot-env`
   - Never included in Docker image
   - Separate from development `.env`
   - Encrypted at rest
   - Access controlled
   - Version controlled
   - Backup enabled
   - Audit logged
   - Rotation policy
   - Access monitoring

2. **Deployment Script (run_always.bash)**
   ```bash
   #!/bin/bash -x 
   docker run -d \
     --restart always \
     -p 8001:8000 \
     --env-file ./slack-bot-env \
     --health-check \
     --memory 2g \
     --cpus 2 \
     --network host \
     --log-driver json-file \
     --log-opt max-size=100m \
     --log-opt max-file=3 \
     sg-slack-bot \
     python -u app/app.py
   ```

   Features:
   - Detached mode (-d)
   - Automatic restart on failure
   - Port mapping (8001:8000)
   - External environment file
   - Unbuffered Python output
   - Health checks
   - Resource limits
   - Network configuration
   - Log rotation
   - Monitoring integration

3. **Deployment Checklist**
   - Environment validation
   - Security scanning
   - Dependency check
   - Configuration review
   - Backup verification
   - Monitoring setup
   - Alert configuration
   - Performance testing
   - Rollback plan
   - Documentation update

4. **Scaling Considerations**
   - Horizontal scaling
   - Load balancing
   - Database sharding
   - Cache distribution
   - Queue management
   - Resource allocation
   - Network topology
   - Monitoring scale
   - Backup strategy
   - Disaster recovery

### Monitoring
- Application logs
- Error tracking
- Performance metrics
- Usage statistics

## Security Considerations

1. **Data Protection**
   - Environment variables stored outside container
   - Production env file separate from development
   - Secure file permissions for env files
   - API key management
   - Request validation
   - JIRA token security
   - User data encryption
   - Secure file storage
   - Access control lists
   - Audit logging

2. **Access Control**
   - Slack workspace permissions
   - Bot user restrictions
   - Command limitations
   - JIRA project access
   - User role management
   - API rate limiting
   - IP whitelisting
   - Session management
   - Token rotation
   - Permission inheritance

3. **Compliance**
   - Rate limiting
   - Data retention
   - Error logging
   - Audit trail
   - GDPR compliance
   - Data privacy
   - User consent
   - Data portability
   - Right to erasure
   - Data minimization

4. **Error Reporting Security**
   - PII handling
   - Data sanitization
   - Access logging
   - User consent tracking
   - Secure transmission
   - Data encryption
   - Access controls
   - Audit trails
   - Retention policies
   - Compliance reporting

## Monitoring and Observability

1. **Application Monitoring**
   - Request rates
   - Response times
   - Error rates
   - Resource usage
   - API quotas
   - Database performance
   - Cache hit rates
   - Memory usage
   - CPU utilization
   - Disk I/O

2. **Error Tracking**
   - Error patterns
   - Stack traces
   - User impact
   - Resolution times
   - Error categories
   - Frequency analysis
   - Severity levels
   - Affected users
   - Resolution status
   - Trend analysis

3. **Performance Metrics**
   - Response latency
   - Throughput
   - Queue lengths
   - Cache efficiency
   - Database queries
   - API calls
   - Resource utilization
   - Bottleneck detection
   - Load patterns
   - Scaling metrics

4. **Usage Statistics**
   - Active users
   - Command usage
   - Feature adoption
   - Error reporting
   - Response patterns
   - User engagement
   - Peak usage times
   - Channel activity
   - Thread lengths
   - User retention

5. **JIRA Integration Metrics**
   - Ticket creation rate
   - Resolution times
   - Priority distribution
   - Category analysis
   - User participation
   - Response quality
   - Automation success
   - Integration health
   - Sync status
   - Error rates
