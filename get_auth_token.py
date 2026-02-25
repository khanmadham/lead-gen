"""
Helper script to obtain Google OAuth tokens in an interactive environment.
Run this on your local machine to authenticate with Google.

Usage:
    python get_auth_token.py

This will:
1. Open a browser for Google OAuth authorization
2. Save the token to credentials/google_token.json
3. You can then copy the token file to your server environment
"""

import os
import sys
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/gmail.send",
]

def main():
    credentials_file = "credentials/google_oauth_credentials.json"
    token_file = "credentials/google_token.json"

    if not os.path.exists(credentials_file):
        print(f"Error: {credentials_file} not found!")
        print("Please ensure you have downloaded the OAuth credentials from Google Cloud Console.")
        sys.exit(1)

    print("Starting Google OAuth authentication...")
    print("A browser window will open. Please authorize the application.\n")

    flow = InstalledAppFlow.from_client_secrets_file(credentials_file, SCOPES)
    creds = flow.run_local_server(port=0)

    os.makedirs(os.path.dirname(token_file), exist_ok=True)
    with open(token_file, "w") as f:
        f.write(creds.to_json())

    print(f"\n✓ Success! Token saved to: {token_file}")
    print("\nYou can now use this token in your server environment.")
    print("Copy credentials/google_token.json to your server and the workflow will work.")

if __name__ == "__main__":
    main()
