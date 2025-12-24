# Cursor Usage Analytics

## Overview
A Python CLI tool to fetch and export Cursor AI team usage data. This tool retrieves daily usage statistics from the Cursor API for a specified month and exports the data to CSV format for analysis and reporting.

## Features
- Fetch team usage data from Cursor API
- Monthly data export to CSV format
- Timezone conversion (IST to UTC)
- Comprehensive usage metrics including:
  - Lines of code added/deleted
  - Agent and chat requests
  - Tab completions and accepts
  - Model usage statistics
  - User activity tracking

## Prerequisites
- Python 3.x
- Cursor API key (CURSOR_API_KEY)

## Installation

1. Clone this repository
2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Configure your API key:
```bash
cp sample.env .env
# Edit .env and add your CURSOR_API_KEY
```

## Configuration

Create a `.env` file in the project root with your Cursor API key:
```
CURSOR_API_KEY=your_api_key_here
```

## Usage

Fetch usage data for a specific month:
```bash
python get_cursor_usage.py --month <MONTH> --year <YEAR>
```

### Examples

Fetch data for May 2025:
```bash
python get_cursor_usage.py --month 5 --year 2025
```

Fetch data for August 2025:
```bash
python get_cursor_usage.py --month 8 --year 2025
```

## Output

The tool generates CSV files in the format `MM-YYYY.csv` containing:
- **date**: Unix timestamp in milliseconds
- **day**: Date string
- **userId**: User identifier
- **email**: User email
- **isActive**: Activity status
- **acceptedLinesAdded/Deleted**: Accepted code changes
- **agentRequests**: Number of agent requests
- **chatRequests**: Number of chat requests
- **composerRequests**: Composer usage
- **mostUsedModel**: AI model preference
- **totalAccepts/Rejects**: Code suggestion statistics
- **totalTabsAccepted/Shown**: Tab completion metrics
- And more usage metrics

## Dependencies

- **requests** (>=2.31.0): HTTP client for API calls
- **pytz** (>=2024.1): Timezone handling
- **python-dotenv** (>=1.0.0): Environment variable management

## License

[Add license information here]
