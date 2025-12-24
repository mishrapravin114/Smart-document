#!/usr/bin/env python3
"""
Gmail Labels API Client

This script connects to Gmail APIs and retrieves Gmail labels using a Bearer token
stored in token_config.json.
"""

import json
import requests
from typing import Dict, List, Optional


def load_token_config() -> Optional[Dict]:
    """
    Load the token configuration from token_config.json
    
    Returns:
        Dict containing token configuration or None if file not found
    """
    try:
        with open('token_config.json', 'r') as file:
            return json.load(file)
    except FileNotFoundError:
        print("Error: token_config.json file not found")
        return None
    except json.JSONDecodeError:
        print("Error: Invalid JSON in token_config.json")
        return None


def get_gmail_labels(token: str) -> Optional[List[Dict]]:
    """
    Get Gmail labels using the Gmail API
    
    Args:
        token: Bearer token for authentication
        
    Returns:
        List of label dictionaries or None if request failed
    """
    url = "https://gmail.googleapis.com/gmail/v1/users/me/labels"
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    
    try:
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        
        data = response.json()
        return data.get('labels', [])
        
    except requests.exceptions.RequestException as e:
        print(f"Error making API request: {e}")
        return None
    except json.JSONDecodeError:
        print("Error: Invalid JSON response from API")
        return None


def display_labels(labels: List[Dict]) -> None:
    """
    Display Gmail labels in a readable format
    
    Args:
        labels: List of label dictionaries from Gmail API
    """
    if not labels:
        print("No labels found.")
        return
    
    print(f"\nFound {len(labels)} Gmail labels:\n")
    print("-" * 60)
    
    for label in labels:
        label_id = label.get('id', 'N/A')
        label_name = label.get('name', 'N/A')
        message_total = label.get('messagesTotal', 0)
        message_unread = label.get('messagesUnread', 0)
        
        print(f"ID: {label_id}")
        print(f"Name: {label_name}")
        print(f"Total Messages: {message_total}")
        print(f"Unread Messages: {message_unread}")
        print("-" * 60)


def main():
    """
    Main function to orchestrate the Gmail labels retrieval
    """
    print("Gmail Labels API Client")
    print("=" * 30)
    
    # Load token configuration
    config = load_token_config()
    if not config:
        return
    
    # Extract token
    token = config.get('token')
    if not token:
        print("Error: No token found in token_config.json")
        return
    
    print("Token loaded successfully")
    
    # Get Gmail labels
    print("Fetching Gmail labels...")
    labels = get_gmail_labels(token)
    
    if labels is None:
        print("Failed to retrieve labels")
        return
    
    # Display labels
    display_labels(labels)


if __name__ == "__main__":
    main() 