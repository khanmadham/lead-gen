"""
Diagnostic script to check Google Sheets connection and permissions.
Run this to debug why leads aren't appearing in the sheet.
"""

import os
import sys
from config import Config
from auth import get_google_credentials
import gspread

def diagnose():
    print("\n" + "=" * 70)
    print("DIAGNOSTIC CHECK")
    print("=" * 70 + "\n")

    config = Config()

    # Check 1: Config values
    print("[1/5] Checking configuration...")
    print(f"  ✓ Google Sheets ID: {config.GOOGLE_SHEETS_ID[:30]}...")
    print(f"  ✓ Google Creds File: {config.GOOGLE_CREDENTIALS_FILE}")
    print(f"  ✓ Google Token File: {config.GOOGLE_TOKEN_FILE}")

    # Check 2: OAuth credentials file
    print("\n[2/5] Checking OAuth credentials file...")
    if os.path.exists(config.GOOGLE_CREDENTIALS_FILE):
        print(f"  ✓ OAuth credentials exist: {config.GOOGLE_CREDENTIALS_FILE}")
    else:
        print(f"  ✗ OAuth credentials missing: {config.GOOGLE_CREDENTIALS_FILE}")
        print("  → You need to download this from Google Cloud Console")
        return

    # Check 3: Token file
    print("\n[3/5] Checking OAuth token file...")
    if os.path.exists(config.GOOGLE_TOKEN_FILE):
        print(f"  ✓ Token file exists (authorized): {config.GOOGLE_TOKEN_FILE}")
    else:
        print(f"  ✗ Token file missing (not authorized): {config.GOOGLE_TOKEN_FILE}")
        print("  → Run 'python main.py scrape' to authorize")
        return

    # Check 4: Connect to Google
    print("\n[4/5] Connecting to Google Sheets...")
    try:
        creds = get_google_credentials(
            config.GOOGLE_CREDENTIALS_FILE,
            config.GOOGLE_TOKEN_FILE,
        )
        print(f"  ✓ Google credentials valid")

        gc = gspread.authorize(creds)
        print(f"  ✓ gspread authorized")

        # Check 5: Access sheet
        print("\n[5/5] Accessing Google Sheet...")
        try:
            spreadsheet = gc.open_by_key(config.GOOGLE_SHEETS_ID)
            print(f"  ✓ Spreadsheet found: {spreadsheet.title}")

            # List worksheets
            worksheets = spreadsheet.worksheets()
            print(f"  ✓ Worksheets in spreadsheet:")
            for ws in worksheets:
                print(f"    - {ws.title} ({ws.row_count} rows, {ws.col_count} cols)")

            # Check for "Leads" sheet
            try:
                leads_sheet = spreadsheet.worksheet("Leads")
                print(f"\n  ✓ 'Leads' worksheet found")
                print(f"    - Rows: {leads_sheet.row_count}")
                print(f"    - Columns: {leads_sheet.col_count}")

                # Get header
                header = leads_sheet.row_values(1)
                print(f"    - Headers: {header[:5]}... (showing first 5)")

                # Count data rows
                all_values = leads_sheet.get_all_values()
                data_rows = len(all_values) - 1  # exclude header
                print(f"    - Data rows: {data_rows}")

                if data_rows == 0:
                    print(f"\n  ⚠️  Sheet exists but has NO data!")
                    print(f"  → Leads are not being written to the sheet")
                    print(f"  → Possible causes:")
                    print(f"     1. Workflow didn't complete successfully")
                    print(f"     2. Error during lead writing")
                    print(f"     3. Authorization failed silently")

            except gspread.WorksheetNotFound:
                print(f"\n  ✗ 'Leads' worksheet NOT found!")
                print(f"  → The sheet may not have been created")
                print(f"  → Try running 'python main.py scrape' again")

        except Exception as e:
            print(f"  ✗ Error accessing sheet: {e}")
            return

    except Exception as e:
        print(f"  ✗ Authorization failed: {e}")
        print(f"  → Try running 'python main.py scrape' to re-authorize")
        return

    print("\n" + "=" * 70)
    print("DIAGNOSTIC COMPLETE")
    print("=" * 70 + "\n")

if __name__ == "__main__":
    diagnose()
