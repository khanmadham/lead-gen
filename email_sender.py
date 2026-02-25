"""
Gmail sender using the Gmail API (OAuth2).

Reads approved lead rows from Google Sheets (passed in as dicts)
and sends each one as a plain-text email from the authenticated user's
Gmail account.
"""
import base64
import time
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

from auth import get_google_credentials
from config import Config


class EmailSender:
    def __init__(self, config: Config):
        self.config = config
        self._service = None

    def _get_service(self):
        if self._service is None:
            creds = get_google_credentials(
                self.config.GOOGLE_CREDENTIALS_FILE,
                self.config.GOOGLE_TOKEN_FILE,
            )
            self._service = build("gmail", "v1", credentials=creds)
        return self._service

    def send(self, lead: dict) -> tuple[bool, str]:
        """
        Send email to a single lead dict (from Google Sheets row).
        Returns (success: bool, error_message: str).
        Column names match the HEADERS list in sheets_manager.py.
        """
        to_email = str(lead.get("Email", "")).strip()
        subject = str(lead.get("Email Subject", "")).strip()
        body = str(lead.get("Email Body", "")).strip()
        recipient_name = str(lead.get("Name", "")).strip()

        if not to_email:
            return False, "No email address"
        if not subject:
            return False, "No email subject"
        if not body:
            return False, "No email body"

        try:
            raw = self._build_raw_message(to_email, recipient_name, subject, body)
            service = self._get_service()
            service.users().messages().send(
                userId="me", body={"raw": raw}
            ).execute()
            return True, ""
        except HttpError as e:
            return False, f"Gmail API error {e.status_code}: {e.reason}"
        except Exception as e:
            return False, str(e)

    def send_batch(
        self,
        leads: list[dict],
        on_sent=None,
        on_failed=None,
        delay_seconds: float = 1.5,
    ) -> tuple[int, int]:
        """
        Send emails for a list of approved leads.
        Calls on_sent(lead) or on_failed(lead, reason) callbacks if provided.
        Returns (sent_count, failed_count).
        """
        sent = 0
        failed = 0
        for lead in leads:
            success, reason = self.send(lead)
            if success:
                sent += 1
                if on_sent:
                    on_sent(lead)
            else:
                failed += 1
                if on_failed:
                    on_failed(lead, reason)
            time.sleep(delay_seconds)
        return sent, failed

    # ------------------------------------------------------------------
    # Internal
    # ------------------------------------------------------------------

    def _build_raw_message(
        self, to_email: str, recipient_name: str, subject: str, body: str
    ) -> str:
        msg = MIMEMultipart("alternative")
        msg["To"] = (
            f"{recipient_name} <{to_email}>" if recipient_name else to_email
        )
        msg["From"] = (
            f"{self.config.SENDER_NAME} <{self.config.SENDER_EMAIL}>"
        )
        msg["Subject"] = subject
        msg.attach(MIMEText(body, "plain"))
        raw_bytes = base64.urlsafe_b64encode(msg.as_bytes())
        return raw_bytes.decode("utf-8")
