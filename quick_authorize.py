"""
Quick authorization helper that generates the auth URL and waits for callback.
"""
import json
import os
from google_auth_oauthlib.flow import InstalledAppFlow

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/gmail.send",
]

credentials_file = "credentials/google_oauth_credentials.json"
token_file = "credentials/google_token.json"

if not os.path.exists(credentials_file):
    print(f"Error: {credentials_file} not found")
    exit(1)

print("\nInitializing Google authorization...")
flow = InstalledAppFlow.from_client_secrets_file(credentials_file, SCOPES)

# Start local server without trying to open browser
# This will wait for OAuth callback on localhost:8080
print("\nAuthorization server starting on localhost:8080...")
print("Waiting for OAuth callback...\n")

try:
    creds = flow.run_local_server(port=8080, open_browser=False)

    # Save token
    os.makedirs(os.path.dirname(token_file), exist_ok=True)
    with open(token_file, "w") as f:
        f.write(creds.to_json())

    print("\n✓ Successfully authorized!")
    print(f"✓ Token saved to {token_file}")

except KeyboardInterrupt:
    print("\n\nAuthorization cancelled.")
    exit(1)
except Exception as e:
    print(f"\nError: {e}")
    exit(1)
