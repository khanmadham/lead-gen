"""
Local JSON-based database for storing leads and email drafts.
This eliminates the need for Google Sheets while maintaining full functionality.
"""
import json
import os
import csv
from datetime import datetime
from pathlib import Path


class LocalDatabase:
    def __init__(self, db_file: str = "leads_database.json"):
        self.db_file = db_file
        self.data = self._load()

    def _load(self) -> dict:
        """Load data from JSON file or initialize empty structure."""
        if os.path.exists(self.db_file):
            with open(self.db_file, "r") as f:
                return json.load(f)
        return {"leads": [], "metadata": {"created": datetime.now().isoformat()}}

    def _save(self):
        """Save data to JSON file."""
        with open(self.db_file, "w") as f:
            json.dump(self.data, f, indent=2)

    def add_leads(self, leads: list[dict]):
        """Add multiple leads to the database."""
        for lead in leads:
            # Ensure required fields
            lead_record = {
                "id": lead.get("id", lead.get("email", "")),
                "name": lead.get("name", ""),
                "first_name": lead.get("first_name", ""),
                "last_name": lead.get("last_name", ""),
                "email": lead.get("email", ""),
                "title": lead.get("title", ""),
                "company_name": lead.get("company_name", ""),
                "company_domain": lead.get("company_domain", ""),
                "ats": lead.get("ats", "Unknown"),
                "status": "PENDING_EMAIL_DRAFT",
                "email_subject": "",
                "email_body": "",
                "email_status": "DRAFT",
                "created_at": datetime.now().isoformat(),
                "updated_at": datetime.now().isoformat(),
            }
            # Don't add duplicates
            if not any(existing["email"] == lead_record["email"] for existing in self.data["leads"]):
                self.data["leads"].append(lead_record)
        self._save()

    def update_lead(self, email: str, **kwargs):
        """Update a lead by email address."""
        for lead in self.data["leads"]:
            if lead["email"] == email:
                lead.update(kwargs)
                lead["updated_at"] = datetime.now().isoformat()
                self._save()
                return True
        return False

    def get_all_leads(self) -> list[dict]:
        """Get all leads."""
        return self.data["leads"]

    def get_leads_by_status(self, status: str) -> list[dict]:
        """Get leads filtered by status."""
        return [l for l in self.data["leads"] if l["status"] == status]

    def get_leads_by_email_status(self, status: str) -> list[dict]:
        """Get leads filtered by email status."""
        return [l for l in self.data["leads"] if l["email_status"] == status]

    def export_to_csv(self, filename: str = "leads_export.csv"):
        """Export leads to CSV file."""
        if not self.data["leads"]:
            print("No leads to export.")
            return

        keys = self.data["leads"][0].keys()
        with open(filename, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=keys)
            writer.writeheader()
            writer.writerows(self.data["leads"])
        print(f"✓ Exported {len(self.data['leads'])} leads to {filename}")

    def export_emails_for_sending(self, filename: str = "emails_to_send.txt"):
        """Export approved emails in a readable format for review."""
        approved = self.get_leads_by_email_status("APPROVED")
        if not approved:
            print("No approved emails to send.")
            return

        with open(filename, "w") as f:
            f.write("=" * 70 + "\n")
            f.write("APPROVED EMAILS FOR SENDING\n")
            f.write("=" * 70 + "\n\n")

            for i, lead in enumerate(approved, 1):
                f.write(f"[{i}/{len(approved)}] TO: {lead['name']} <{lead['email']}>\n")
                f.write(f"Company: {lead['company_name']} | ATS: {lead['ats']}\n")
                f.write(f"Subject: {lead['email_subject']}\n")
                f.write("-" * 70 + "\n")
                f.write(lead["email_body"] + "\n")
                f.write("=" * 70 + "\n\n")

        print(f"✓ Exported {len(approved)} emails to {filename}")

    def get_statistics(self) -> dict:
        """Get workflow statistics."""
        return {
            "total_leads": len(self.data["leads"]),
            "pending_email_draft": len(self.get_leads_by_status("PENDING_EMAIL_DRAFT")),
            "ready_for_review": len(self.get_leads_by_status("READY_FOR_REVIEW")),
            "approved": len(self.get_leads_by_email_status("APPROVED")),
            "sent": len(self.get_leads_by_email_status("SENT")),
            "failed": len(self.get_leads_by_email_status("FAILED")),
        }

    def print_summary(self):
        """Print workflow summary."""
        stats = self.get_statistics()
        print("\n" + "=" * 60)
        print("WORKFLOW SUMMARY")
        print("=" * 60)
        print(f"Total leads:           {stats['total_leads']}")
        print(f"Pending email draft:   {stats['pending_email_draft']}")
        print(f"Ready for review:      {stats['ready_for_review']}")
        print(f"Approved for sending:  {stats['approved']}")
        print(f"Sent:                  {stats['sent']}")
        print(f"Failed:                {stats['failed']}")
        print("=" * 60 + "\n")
