#!/usr/bin/env python3
"""
Fetch Cursor usage data for a specific month and export to CSV.

Usage:
    python get_cursor_usage.py --month 8 --year 2025
"""

import argparse
import csv
import json
import os
import sys
from datetime import datetime
from calendar import monthrange

import requests
import pytz
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# API Configuration
API_URL = "https://api.cursor.com/teams/daily-usage-data"
API_KEY = os.getenv('CURSOR_API_KEY')

# Timezone
IST = pytz.timezone('Asia/Kolkata')  # GMT+5:30


def get_month_timestamps(month, year):
    """
    Convert month and year to Unix timestamps in milliseconds.

    Args:
        month: Month (1-12)
        year: Year (e.g., 2025)

    Returns:
        tuple: (start_timestamp, end_timestamp) in milliseconds
    """
    # Get first day of month at 00:00:00 IST
    start_date = IST.localize(datetime(year, month, 1, 0, 0, 0))

    # Get last day of month at 23:59:59 IST
    last_day = monthrange(year, month)[1]
    end_date = IST.localize(datetime(year, month, last_day, 23, 59, 59))

    # Convert to UTC and then to Unix timestamp in milliseconds
    start_timestamp = int(start_date.astimezone(pytz.UTC).timestamp() * 1000)
    end_timestamp = int(end_date.astimezone(pytz.UTC).timestamp() * 1000)

    return start_timestamp, end_timestamp


def fetch_usage_data(start_ts, end_ts):
    """
    Fetch usage data from Cursor API.

    Args:
        start_ts: Start timestamp in milliseconds
        end_ts: End timestamp in milliseconds

    Returns:
        dict: API response JSON
    """
    payload = {
        "startDate": start_ts,
        "endDate": end_ts
    }

    response = requests.post(
        API_URL,
        auth=(API_KEY, ''),
        headers={"Content-Type": "application/json"},
        json=payload
    )

    response.raise_for_status()
    return response.json()


def write_csv(data, output_file):
    """
    Write usage data to CSV file.

    Args:
        data: List of usage records
        output_file: Output CSV file path
    """
    if not data:
        print("No data to write")
        return

    # Get all possible field names from all records
    fieldnames = set()
    for record in data:
        fieldnames.update(record.keys())

    # Sort fieldnames for consistent output, with key fields first
    priority_fields = ['date', 'day', 'userId', 'email', 'isActive']
    sorted_fields = priority_fields + sorted(fieldnames - set(priority_fields))

    with open(output_file, 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=sorted_fields)
        writer.writeheader()
        writer.writerows(data)

    print(f"Successfully wrote {len(data)} records to {output_file}")


def main():
    parser = argparse.ArgumentParser(
        description='Fetch Cursor usage data for a specific month and export to CSV'
    )
    parser.add_argument('--month', type=int, required=True,
                        help='Month (1-12)')
    parser.add_argument('--year', type=int, required=True,
                        help='Year (e.g., 2025)')

    args = parser.parse_args()

    # Validate API key
    if not API_KEY:
        print("Error: CURSOR_API_KEY environment variable not set")
        print("Please create a .env file with CURSOR_API_KEY=your_api_key")
        sys.exit(1)

    # Validate month
    if not 1 <= args.month <= 12:
        print(f"Error: Month must be between 1 and 12, got {args.month}")
        sys.exit(1)

    # Generate output filename
    output_file = f"{args.month:02d}-{args.year}.csv"

    # Get timestamps
    start_ts, end_ts = get_month_timestamps(args.month, args.year)
    print(f"Fetching data for {args.month:02d}/{args.year}")
    print(f"Start timestamp: {start_ts} ({datetime.fromtimestamp(start_ts/1000, pytz.UTC).isoformat()})")
    print(f"End timestamp: {end_ts} ({datetime.fromtimestamp(end_ts/1000, pytz.UTC).isoformat()})")

    # Fetch data
    try:
        response_data = fetch_usage_data(start_ts, end_ts)
        usage_data = response_data.get('data', [])

        # Write to CSV
        write_csv(usage_data, output_file)

    except requests.exceptions.RequestException as e:
        print(f"Error fetching data: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()
