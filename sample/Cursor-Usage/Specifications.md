# Specifications

## Functional Requirements

### Core Features
- **API Data Retrieval**: Fetch team usage data from Cursor API endpoint
- **Date Range Processing**: Convert month/year to Unix timestamps with timezone support
- **CSV Export**: Export usage data to structured CSV format
- **User Activity Tracking**: Track individual user metrics and activity status
- **Usage Metrics Collection**: Collect comprehensive code and AI usage statistics

### Data Collection
- Daily usage data for all team members
- Code modification metrics (lines added/deleted)
- AI interaction metrics (agent requests, chat requests, composer usage)
- Tab completion statistics
- Model preference tracking
- File extension usage patterns

### Command Line Interface
- Month parameter (1-12)
- Year parameter (e.g., 2025)
- Automatic output file naming: `MM-YYYY.csv`
- Error handling and validation

## Non-Functional Requirements

### Performance
- Efficient API calls with single request per month
- Streaming CSV write for large datasets
- Minimal memory footprint

### Reliability
- API key validation before execution
- HTTP error handling with clear error messages
- Input validation (month range, year format)
- Graceful failure handling

### Security
- API key stored in environment variables (.env file)
- No hardcoded credentials
- API key not logged or exposed in output

### Maintainability
- Clear code structure with documented functions
- Type hints in function signatures
- Comprehensive docstrings
- Modular design for easy updates

## Technical Specifications

### Dependencies
- **requests** (>=2.31.0): HTTP client for API communication
- **pytz** (>=2024.1): Timezone conversions (IST to UTC)
- **python-dotenv** (>=1.0.0): Environment variable management

### System Requirements
- Python 3.x (3.7+)
- Internet connectivity for API access
- Write permissions for CSV output files

### Environment Variables
- **CURSOR_API_KEY**: Required authentication key for Cursor API

## API Specifications

### Endpoint
```
POST https://api.cursor.com/teams/daily-usage-data
```

### Authentication
- HTTP Basic Authentication
- Username: API key (from CURSOR_API_KEY)
- Password: Empty string

### Request Format
```json
{
  "startDate": <timestamp_ms>,
  "endDate": <timestamp_ms>
}
```

### Response Format
```json
{
  "data": [
    {
      "date": <timestamp_ms>,
      "day": "<date_string>",
      "userId": "<user_id>",
      "email": "<email>",
      "isActive": <boolean>,
      "acceptedLinesAdded": <number>,
      "acceptedLinesDeleted": <number>,
      "agentRequests": <number>,
      "chatRequests": <number>,
      "composerRequests": <number>,
      "mostUsedModel": "<model_name>",
      "totalAccepts": <number>,
      "totalRejects": <number>,
      "totalTabsAccepted": <number>,
      "totalTabsShown": <number>,
      ...
    }
  ]
}
```

## Data Schema

### CSV Output Fields
| Field | Type | Description |
|-------|------|-------------|
| date | Integer | Unix timestamp in milliseconds |
| day | String | Date string (YYYY-MM-DD) |
| userId | String | Unique user identifier |
| email | String | User email address |
| isActive | Boolean | User activity status |
| acceptedLinesAdded | Integer | Lines of code added and accepted |
| acceptedLinesDeleted | Integer | Lines of code deleted and accepted |
| agentRequests | Integer | Number of agent requests |
| apiKeyReqs | Integer | API key requests |
| applyMostUsedExtension | String | Most used file extension for applies |
| bugbotUsages | Integer | Bug bot usage count |
| chatRequests | Integer | Number of chat requests |
| clientVersion | String | Cursor client version |
| cmdkUsages | Integer | Command palette usage |
| composerRequests | Integer | Composer feature usage |
| mostUsedModel | String | Most frequently used AI model |
| subscriptionIncludedReqs | Integer | Subscription-included requests |
| tabMostUsedExtension | String | Most used file extension for tabs |
| totalAccepts | Integer | Total accepted suggestions |
| totalApplies | Integer | Total applied suggestions |
| totalLinesAdded | Integer | Total lines added |
| totalLinesDeleted | Integer | Total lines deleted |
| totalRejects | Integer | Total rejected suggestions |
| totalTabsAccepted | Integer | Total tab completions accepted |
| totalTabsShown | Integer | Total tab completions shown |
| usageBasedReqs | Integer | Usage-based requests |

## Timezone Handling

### Input Timezone
- **Asia/Kolkata (IST)**: GMT+5:30
- Month start: First day at 00:00:00 IST
- Month end: Last day at 23:59:59 IST

### Storage Timezone
- **UTC**: Converted for API requests
- Timestamps stored as Unix milliseconds
