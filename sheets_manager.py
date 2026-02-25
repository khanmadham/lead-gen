"""
Google Sheets manager using gspread.

Sheet schema (columns in order):
  A  ID               LinkedIn profile ID (deduplication key)
  B  Name
  C  Title
  D  Company
  E  Email
  F  LinkedIn URL
  G  Company Domain
  H  ATS
  I  Headcount
  J  Location
  K  Recent Activity   (used for email personalization)
  L  Open Roles        (roles the company is currently hiring for)
  M  Email Subject     (filled by email_drafter.py)
  N  Email Body        (filled by email_drafter.py)
  O  Status            PENDING_REVIEW | APPROVED | SENT | FAILED
  P  Sent At
  Q  Notes
"""
import gspread
from datetime import datetime
from auth import get_google_credentials
from config import Config

SHEET_NAME = "Leads"

HEADERS = [
    "ID",
    "Name",
    "Title",
    "Company",
    "Email",
    "LinkedIn URL",
    "Company Domain",
    "ATS",
    "Headcount",
    "Location",
    "Recent Activity",
    "Open Roles",
    "Email Subject",
    "Email Body",
    "Status",
    "Sent At",
    "Notes",
]

# Column index (1-based) for quick updates
COL = {h: i + 1 for i, h in enumerate(HEADERS)}


class SheetsManager:
    def __init__(self, config: Config):
        self.config = config
        self.sheet = self._connect()

    def _connect(self) -> gspread.Worksheet:
        creds = get_google_credentials(
            self.config.GOOGLE_CREDENTIALS_FILE,
            self.config.GOOGLE_TOKEN_FILE,
        )
        gc = gspread.authorize(creds)
        spreadsheet = gc.open_by_key(self.config.GOOGLE_SHEETS_ID)

        try:
            ws = spreadsheet.worksheet(SHEET_NAME)
        except gspread.WorksheetNotFound:
            ws = spreadsheet.add_worksheet(title=SHEET_NAME, rows=1000, cols=len(HEADERS))
            ws.append_row(HEADERS, value_input_option="RAW")
            # Freeze header row
            ws.freeze(rows=1)

        return ws

    # ------------------------------------------------------------------
    # Write helpers
    # ------------------------------------------------------------------

    def get_existing_ids(self) -> set[str]:
        """Return the set of lead IDs already in the sheet (for deduplication)."""
        try:
            col_values = self.sheet.col_values(COL["ID"])
            return set(col_values[1:])  # skip header
        except Exception:
            return set()

    def add_leads(self, leads: list[dict]) -> int:
        """
        Append new leads (skipping duplicates by ID).
        Returns number of rows actually added.
        """
        existing_ids = self.get_existing_ids()
        rows = []
        for lead in leads:
            if lead.get("id") in existing_ids:
                continue
            rows.append(self._lead_to_row(lead))
            existing_ids.add(lead.get("id", ""))

        if rows:
            self.sheet.append_rows(rows, value_input_option="RAW")
        return len(rows)

    def add_drafts(self, drafts: list[dict]) -> None:
        """
        Write email subject + body into the matching rows (matched by lead ID).
        """
        all_records = self.sheet.get_all_records()

        for draft in drafts:
            lead_id = draft.get("id", "")
            for row_idx, record in enumerate(all_records, start=2):  # row 1 = header
                if str(record.get("ID", "")) == str(lead_id):
                    self.sheet.update_cell(row_idx, COL["Email Subject"], draft.get("subject", ""))
                    self.sheet.update_cell(row_idx, COL["Email Body"], draft.get("body", ""))
                    break

    # ------------------------------------------------------------------
    # Read helpers
    # ------------------------------------------------------------------

    def get_approved_leads(self) -> list[dict]:
        """Return all rows where Status == APPROVED, with row_number attached."""
        all_records = self.sheet.get_all_records()
        approved = []
        for row_idx, record in enumerate(all_records, start=2):
            if str(record.get("Status", "")).upper() == "APPROVED":
                record["_row"] = row_idx
                approved.append(record)
        return approved

    def get_status_summary(self) -> dict[str, int]:
        """Return a count of leads per status."""
        all_records = self.sheet.get_all_records()
        summary: dict[str, int] = {}
        for record in all_records:
            status = str(record.get("Status", "UNKNOWN")).upper() or "UNKNOWN"
            summary[status] = summary.get(status, 0) + 1
        return summary

    # ------------------------------------------------------------------
    # Status updates
    # ------------------------------------------------------------------

    def mark_sent(self, row: int) -> None:
        self.sheet.update_cell(row, COL["Status"], "SENT")
        self.sheet.update_cell(
            row, COL["Sent At"], datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        )

    def mark_failed(self, row: int, reason: str = "") -> None:
        self.sheet.update_cell(row, COL["Status"], "FAILED")
        if reason:
            self.sheet.update_cell(row, COL["Notes"], f"Error: {reason[:200]}")

    # ------------------------------------------------------------------
    # Internal
    # ------------------------------------------------------------------

    def _lead_to_row(self, lead: dict) -> list:
        return [
            lead.get("id", ""),
            lead.get("name", ""),
            lead.get("title", ""),
            lead.get("company_name", ""),
            lead.get("email", ""),
            lead.get("linkedin_url", ""),
            lead.get("company_domain", ""),
            lead.get("ats", ""),
            lead.get("headcount", ""),
            lead.get("location", ""),
            lead.get("recent_activity", ""),
            lead.get("open_roles", ""),
            "",              # Email Subject (filled later)
            "",              # Email Body (filled later)
            "PENDING_REVIEW",
            "",              # Sent At
            "",              # Notes
        ]
