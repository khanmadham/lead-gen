"""
Standalone lead generation workflow that works entirely locally.
No Google Sheets, no complex OAuth - just works!

Usage:
    python run_local_workflow.py                    # Run full workflow
    python run_local_workflow.py --draft-only       # Just draft emails
    python run_local_workflow.py --export-csv       # Export to CSV
    python run_local_workflow.py --export-emails    # Export emails for sending
    python run_local_workflow.py --status           # Show summary
"""

import sys
import argparse
import os
from datetime import datetime
from local_database import LocalDatabase
from config import Config
from email_drafter import EmailDrafter
from hunter_lead_source import HunterLeadSource
from enrichment import LeadEnricher


def run_full_workflow(config: Config, max_leads: int = 10):
    """Run the complete workflow: discover -> enrich -> draft -> store."""
    db = LocalDatabase("leads_database.json")

    print("\n" + "=" * 70)
    print("LOCAL LEAD GENERATION WORKFLOW")
    print("=" * 70)

    # STEP 1: Discover leads
    print("\n[STEP 1/4] Discovering Leads from Hunter.io...")
    hunter = HunterLeadSource(config)
    leads = hunter.get_leads(max_results=max_leads)

    if not leads:
        print("  ✗ No leads found. Check Hunter.io API key and companies.txt")
        return

    print(f"  ✓ Found {len(leads)} leads")

    # STEP 2: Enrich leads
    print("\n[STEP 2/4] Enriching Leads (ATS Detection)...")
    enricher = LeadEnricher(config)
    enriched_leads = [enricher.enrich(lead) for lead in leads]
    print(f"  ✓ Enrichment complete")

    # STEP 3: Store in local database
    print("\n[STEP 3/4] Storing Leads Locally...")
    db.add_leads(enriched_leads)
    print(f"  ✓ Stored in leads_database.json")

    # STEP 4: Draft emails
    print("\n[STEP 4/4] Drafting Personalized Emails with GPT-4...")
    drafter = EmailDrafter(config)
    pending_leads = db.get_leads_by_status("PENDING_EMAIL_DRAFT")

    try:
        drafts = drafter.draft_all(pending_leads)
        for draft in drafts:
            db.update_lead(
                draft["email"],
                email_subject=draft["subject"],
                email_body=draft["body"],
                status="READY_FOR_REVIEW",
                email_status="DRAFT",
            )
        print(f"  ✓ Successfully drafted {len(drafts)} emails")
    except Exception as e:
        print(f"  ✗ Email drafting failed: {str(e)}")
        for lead in pending_leads:
            db.update_lead(lead["email"], status="ERROR", email_status="FAILED")

    print("\n" + "=" * 70)
    print("WORKFLOW COMPLETE!")
    print("=" * 70)

    # Show summary
    db.print_summary()

    # Export options
    print("\nAvailable commands:")
    print("  python run_local_workflow.py --export-csv      (Export to CSV)")
    print("  python run_local_workflow.py --export-emails   (View email drafts)")
    print("  python run_local_workflow.py --status          (Show summary)\n")


def draft_emails_only(config: Config):
    """Draft emails for existing leads in database."""
    db = LocalDatabase("leads_database.json")

    pending_leads = db.get_leads_by_status("PENDING_EMAIL_DRAFT")
    if not pending_leads:
        print("No leads pending email draft.")
        return

    print(f"\nDrafting emails for {len(pending_leads)} leads...\n")

    drafter = EmailDrafter(config)

    try:
        drafts = drafter.draft_all(pending_leads)
        for draft in drafts:
            db.update_lead(
                draft["email"],
                email_subject=draft["subject"],
                email_body=draft["body"],
                status="READY_FOR_REVIEW",
                email_status="DRAFT",
            )
        print(f"\n✓ Email drafting complete! {len(drafts)} emails ready for review")
    except Exception as e:
        print(f"\n✗ Email drafting failed: {str(e)}")

    db.print_summary()


def export_csv(config: Config):
    """Export leads to CSV."""
    db = LocalDatabase("leads_database.json")
    db.export_to_csv("leads_export.csv")
    print("Open leads_export.csv to view and edit leads.")


def export_emails(config: Config):
    """Export approved emails for review/sending."""
    db = LocalDatabase("leads_database.json")

    approved = db.get_leads_by_email_status("APPROVED")
    if not approved:
        print("\nNo approved emails yet.")
        print("\nTo approve emails:")
        print("  1. Open leads_database.json")
        print("  2. Change 'email_status' from 'DRAFT' to 'APPROVED' for emails you want to send")
        print("  3. Run: python run_local_workflow.py --export-emails\n")
        return

    db.export_emails_for_sending("emails_to_send.txt")
    print("\nOpen emails_to_send.txt to review emails before sending.")
    print(f"Ready to send {len(approved)} emails!")


def show_status(config: Config):
    """Show workflow status."""
    db = LocalDatabase("leads_database.json")
    db.print_summary()

    leads = db.get_all_leads()
    if leads:
        print("\nRecent Leads:")
        for lead in leads[:5]:
            print(f"  • {lead['name']} @ {lead['company_name']} ({lead['email_status']})")


def main():
    parser = argparse.ArgumentParser(
        description="Local lead generation workflow (no Google Sheets required)"
    )
    parser.add_argument(
        "--draft-only",
        action="store_true",
        help="Only draft emails for existing leads",
    )
    parser.add_argument(
        "--export-csv",
        action="store_true",
        help="Export leads to CSV",
    )
    parser.add_argument(
        "--export-emails",
        action="store_true",
        help="Export approved emails for sending",
    )
    parser.add_argument(
        "--status",
        action="store_true",
        help="Show workflow status",
    )
    parser.add_argument(
        "--max-leads",
        type=int,
        default=10,
        help="Max leads to discover (default: 10)",
    )

    args = parser.parse_args()
    config = Config()

    if args.draft_only:
        draft_emails_only(config)
    elif args.export_csv:
        export_csv(config)
    elif args.export_emails:
        export_emails(config)
    elif args.status:
        show_status(config)
    else:
        # Run full workflow
        run_full_workflow(config, max_leads=args.max_leads)


if __name__ == "__main__":
    main()
