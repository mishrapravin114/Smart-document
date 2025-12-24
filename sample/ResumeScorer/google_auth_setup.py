"""
Gmail Authentication Setup Script
Converts client_secret.json to gmail_credentials.json for Langflow Gmail Advanced Extractor

Usage:
    python gmail_auth_setup.py path/to/client_secret.json
"""

import json
import sys
from pathlib import Path
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow


SCOPES = [
    'https://mail.google.com/',                        
    'https://www.googleapis.com/auth/drive',            
    'https://www.googleapis.com/auth/spreadsheets',     
    'https://www.googleapis.com/auth/documents',        
    'https://www.googleapis.com/auth/calendar',  
    'https://www.googleapis.com/auth/gmail.readonly',  
]

def setup_gmail_credentials(client_secret_path: str, output_path: str = "gmail_credentials.json"):
    """
    Set up Gmail credentials from client_secret file
    
    Args:
        client_secret_path: Path to the client_secret_*.json file
        output_path: Output path for gmail_credentials.json
    """
   
    if not Path(client_secret_path).exists():
        print(f"Error: Client secret file not found: {client_secret_path}")
        return False
    
    try:
        print("Setting up Gmail authentication...")
        print("This will open a browser window for Google OAuth authentication")
        print("Please sign in with the Gmail account you want to use for resume extraction")
        
        
        flow = InstalledAppFlow.from_client_secrets_file(client_secret_path, SCOPES)
        

        creds = flow.run_local_server(port=0)
        

        credentials_dict = {
            "token": creds.token,
            "refresh_token": creds.refresh_token,
            "token_uri": creds.token_uri,
            "client_id": creds.client_id,
            "client_secret": creds.client_secret,
            "expiry": creds.expiry.isoformat() if creds.expiry else None
        }
        
   
        with open(output_path, 'w') as f:
            json.dump(credentials_dict, f, indent=2)
        
        print(f"Success! Gmail credentials saved to: {output_path}")
        print(f"Authenticated Gmail account: {get_email_address(creds)}")
        print(f" Token expires: {creds.expiry}")
        print("\n Next steps:")
        print(f"1. Copy the contents of {output_path}")
        print("2. Paste into the Gmail Advanced Extractor 'Credentials JSON' field in Langflow")
        print("3. Configure your target labels (INBOX, IMPORTANT, etc.)")
        print("4. Run your resume extraction flow!")
        
        return True
        
    except Exception as e:
        print(f" Error during authentication: {str(e)}")
        return False

def get_email_address(creds):
    """Get the email address of the authenticated user"""
    try:
        from googleapiclient.discovery import build
        service = build('gmail', 'v1', credentials=creds)
        profile = service.users().getProfile(userId='me').execute()
        return profile.get('emailAddress', 'Unknown')
    except:
        return 'Unknown'

def main():
    print("Gmail Authentication Setup for Langflow")
    print("=" * 50)
    
    if len(sys.argv) != 2:
        print("Usage: python gmail_auth_setup.py <path_to_client_secret.json>")
        print("\nExample:")
        print("python gmail_auth_setup.py client_secret_12345-abcdef.apps.googleusercontent.com.json")
        sys.exit(1)
    
    client_secret_path = sys.argv[1]
    

    success = setup_gmail_credentials(client_secret_path)
    
    if success:
        print("\n Setup completed successfully!")
        print("Your Gmail Advanced Extractor is ready to use!")
    else:
        print("\n Setup failed. Please check the error messages above.")
        sys.exit(1)

if __name__ == "__main__":
    main() 