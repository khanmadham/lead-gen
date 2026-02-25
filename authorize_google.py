"""
Get Google OAuth authorization token interactively.
This script generates an authorization URL, opens it in a browser,
and saves the token for use in the workflow.
"""

import os
import sys
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/gmail.send",
]

def authorize():
    """Get authorization from user and save token."""
    credentials_file = "credentials/google_oauth_credentials.json"
    token_file = "credentials/google_token.json"

    if not os.path.exists(credentials_file):
        print(f"Error: {credentials_file} not found!")
        sys.exit(1)

    print("\n" + "=" * 70)
    print("GOOGLE AUTHORIZATION")
    print("=" * 70)
    print("\nStarting authorization process...")
    print("A browser window will open for you to authorize.\n")

    flow = InstalledAppFlow.from_client_secrets_file(
        credentials_file, SCOPES
    )

    # Try to open browser, if that fails just print the URL
    try:
        creds = flow.run_local_server(port=8080, open_browser=True)
        print("\n✓ Authorization successful!")
    except Exception as e:
        print(f"\nBrowser open failed, trying manual authorization...")
        creds = flow.run_local_server(port=8080, open_browser=False)
        print("\n✓ Authorization successful!")

    # Save token
    os.makedirs(os.path.dirname(token_file), exist_ok=True)
    with open(token_file, "w") as f:
        f.write(creds.to_json())

    print(f"\n✓ Token saved to: {token_file}")
    print("  The workflow can now access Google Sheets and Gmail\n")
    print("=" * 70)

if __name__ == "__main__":
    authorize()
