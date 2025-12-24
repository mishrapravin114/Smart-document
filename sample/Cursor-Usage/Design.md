# Design Document

## Architecture Overview

### System Architecture
The Cursor Usage Analytics tool is designed as a command-line application that interfaces with the Cursor API to retrieve team usage data and export it to CSV format. The architecture follows a simple, linear data flow pattern:

```
CLI Input → Timestamp Conversion → API Request → Data Processing → CSV Export
```

### High-Level Design
- **Type**: Command-line utility (CLI)
- **Pattern**: ETL (Extract, Transform, Load)
  - **Extract**: Fetch data from Cursor API
  - **Transform**: Process timestamps and data structures
  - **Load**: Write to CSV files

### Components

#### 1. **CLI Interface Module**
- Handles command-line argument parsing
- Validates user input (month, year)
- Manages error reporting and user feedback

#### 2. **Timestamp Converter**
- Converts human-readable dates to Unix timestamps
- Handles timezone conversions (IST to UTC)
- Calculates month start and end timestamps

#### 3. **API Client**
- Manages HTTP communication with Cursor API
- Handles authentication using API key
- Processes API responses and error handling

#### 4. **CSV Writer**
- Formats JSON data to CSV structure
- Handles dynamic field mapping
- Manages file I/O operations

#### 5. **Configuration Manager**
- Loads environment variables from .env file
- Validates API key presence
- Manages application constants

## Design Patterns

### Command Pattern
The CLI interface implements the command pattern, encapsulating the entire operation (fetch and export) as a single executable command with parameters.

### Repository Pattern
The API client acts as a repository, abstracting the data access layer and providing a clean interface for data retrieval.

### Strategy Pattern
Timezone conversion and CSV formatting use strategy patterns to allow for flexible configuration and future extensibility.

## Data Flow

### 1. Initialization Phase
```
Load .env → Validate API Key → Parse CLI Arguments
```

### 2. Timestamp Calculation Phase
```
Month/Year Input → IST Datetime Objects → UTC Conversion → Unix Milliseconds
```

### 3. Data Retrieval Phase
```
Create API Payload → HTTP POST Request → Receive JSON Response → Extract Data Array
```

### 4. Export Phase
```
Determine CSV Fields → Write Header Row → Write Data Rows → Close File
```

## Data Models

### Request Payload
```python
{
    "startDate": int,  # Unix timestamp in milliseconds
    "endDate": int     # Unix timestamp in milliseconds
}
```

### API Response
```python
{
    "data": [
        {
            "date": int,
            "day": str,
            "userId": str,
            "email": str,
            "isActive": bool,
            "acceptedLinesAdded": int,
            "acceptedLinesDeleted": int,
            "agentRequests": int,
            "chatRequests": int,
            "composerRequests": int,
            "mostUsedModel": str,
            # ... additional metrics
        }
    ]
}
```

### CSV Record
Each record contains all available fields from the API response, with priority fields (date, day, userId, email, isActive) ordered first.

## Function Design

### `get_month_timestamps(month: int, year: int) -> tuple[int, int]`
**Purpose**: Convert month/year to Unix timestamp range in milliseconds

**Algorithm**:
1. Create datetime object for first day of month at 00:00:00 IST
2. Create datetime object for last day of month at 23:59:59 IST
3. Convert both to UTC timezone
4. Convert to Unix timestamps in milliseconds
5. Return as tuple (start, end)

### `fetch_usage_data(start_ts: int, end_ts: int) -> dict`
**Purpose**: Retrieve usage data from Cursor API

**Algorithm**:
1. Create JSON payload with timestamps
2. Send POST request with basic auth
3. Raise exception on HTTP errors
4. Return parsed JSON response

### `write_csv(data: list, output_file: str) -> None`
**Purpose**: Write usage data to CSV file

**Algorithm**:
1. Extract all unique field names from records
2. Sort fields (priority fields first, rest alphabetically)
3. Open file for writing
4. Write header row
5. Write all data rows
6. Report success with record count

## Interface Design

### Command Line Interface
```bash
python get_cursor_usage.py --month <MONTH> --year <YEAR>
```

**Parameters**:
- `--month`: Integer 1-12 (required)
- `--year`: Integer, e.g., 2025 (required)

**Output**:
- Console: Progress messages and status
- File: `MM-YYYY.csv` in current directory

**Exit Codes**:
- 0: Success
- 1: Error (API key missing, invalid input, API failure)

### API Integration
**Endpoint**: `POST https://api.cursor.com/teams/daily-usage-data`

**Authentication**: HTTP Basic Auth
- Username: API key value
- Password: Empty string

**Headers**:
```
Content-Type: application/json
```

## Technology Stack

### Language & Runtime
- **Python 3.x**: Core language (3.7+)
- **argparse**: Built-in CLI argument parser
- **csv**: Built-in CSV file handling
- **json**: Built-in JSON processing
- **os, sys**: Built-in system utilities
- **datetime, calendar**: Built-in date/time handling

### External Libraries
- **requests** (>=2.31.0): HTTP client for API communication
  - Robust error handling
  - Easy authentication
  - JSON response parsing
- **pytz** (>=2024.1): Timezone manipulation
  - Accurate timezone conversions
  - DST handling
- **python-dotenv** (>=1.0.0): Environment variable management
  - Secure credential storage
  - Easy configuration

### File Formats
- **Input**: .env (environment variables)
- **Output**: CSV (comma-separated values)
- **Exchange**: JSON (API communication)

## Error Handling Strategy

### Validation Errors
- Month out of range: Exit with clear message
- Missing API key: Exit with setup instructions

### API Errors
- Network failures: Raise RequestException with details
- HTTP errors: Raise HTTPError with status code
- Empty data: Report but continue (no records written)

### File I/O Errors
- Write failures: Propagate exception to user
- Permission errors: Standard Python exception handling

## Security Considerations

### API Key Management
- Stored in .env file (not committed to version control)
- Loaded at runtime via python-dotenv
- Never logged or exposed in output
- Used only for authentication

### Data Privacy
- No data transformation that could compromise privacy
- Raw API data exported as-is
- No persistent storage beyond CSV files

## Extensibility

### Future Enhancements
1. **Multiple timezone support**: Configurable timezone parameter
2. **Date range queries**: Custom start/end dates
3. **Filtering options**: Filter by user, activity status, etc.
4. **Multiple output formats**: JSON, Excel, database export
5. **Aggregation**: Summary statistics and reports
6. **Incremental updates**: Append to existing files
