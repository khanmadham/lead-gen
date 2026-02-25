"""
Unified Google OAuth2 manager.
Handles authentication for both Google Sheets and Gmail in a single flow.
Token is persisted to disk and auto-refreshed on subsequent runs.
"""
import os
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/gmail.send",
]


def get_google_credentials(credentials_file: str, token_file: str) -> Credentials:
    """
    Returns valid Google credentials, prompting browser OAuth on first run.
    Saves and reuses token on subsequent runs.
    """
    creds = None

    if os.path.exists(token_file):
        creds = Credentials.from_authorized_user_file(token_file, SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(credentials_file, SCOPES)
            # Try to open browser, fall back to manual URL if not available
            try:
                creds = flow.run_local_server(port=0, open_browser=True)
            except Exception as e:
                print(f"\n  Unable to open browser automatically: {e}")
                print("\n  Using manual authorization...")
                print("  Visit the following URL in your browser and authorize access:\n")
                creds = flow.run_local_server(port=0, open_browser=False)

        os.makedirs(os.path.dirname(token_file), exist_ok=True)
        with open(token_file, "w") as f:
            f.write(creds.to_json())

    return creds
