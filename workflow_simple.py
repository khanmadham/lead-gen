"""
Simplified lead generation workflow - no Google Sheets, just local storage.
One command does everything: discover → enrich → draft → export

Usage:
    python workflow_simple.py                      # Full workflow
    python workflow_simple.py --output leads.csv   # Specify output file
"""

import sys
import argparse
import json
import csv
from datetime import datetime
from config import Config
from email_drafter import EmailDrafter
from hunter_lead_source import HunterLeadSource
from enrichment import LeadEnricher


def run_workflow(config: Config, max_leads: int = 10, output_file: str = None):
    """Run the complete workflow and export results."""

    print("\n" + "=" * 80)
    print("LEAD GENERATION WORKFLOW — NO GOOGLE SHEETS REQUIRED")
    print("=" * 80)

    # STEP 1: Discover leads
    print("\n[STEP 1/4] Discovering Leads from Hunter.io...")
    hunter = HunterLeadSource(config)
    leads = hunter.get_leads(max_results=max_leads)

    if not leads:
        print("  ✗ No leads found.")
        return False

    print(f"  ✓ Found {len(leads)} leads\n")

    # STEP 2: Enrich leads
    print("[STEP 2/4] Enriching Leads (ATS Detection)...")
    enricher = LeadEnricher(config)
    leads = [enricher.enrich(lead) for lead in leads]
    print(f"  ✓ Enrichment complete\n")

    # STEP 3: Draft emails
    print("[STEP 3/4] Drafting Personalized Emails with GPT-4...")
    drafter = EmailDrafter(config)
    drafts = drafter.draft_all(leads)
    print(f"  ✓ Successfully drafted {len(drafts)} emails\n")

    # Merge drafts back into leads
    draft_map = {d["email"]: d for d in drafts}
    for lead in leads:
        if lead["email"] in draft_map:
            draft = draft_map[lead["email"]]
            lead["email_subject"] = draft["subject"]
            lead["email_body"] = draft["body"]
            lead["status"] = "READY"
        else:
            lead["status"] = "NO_EMAIL"

    # STEP 4: Export
    print("[STEP 4/4] Exporting Results...")

    if output_file is None:
        output_file = f"leads_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"

    # Export to CSV
    export_to_csv(leads, output_file)

    # Also create a detailed email preview file
    email_file = output_file.replace(".csv", "_emails.txt")
    export_emails_preview(leads, email_file)

    print(f"  ✓ Exported {len(leads)} leads\n")

    # STEP 5: Summary
    print("=" * 80)
    print("WORKFLOW COMPLETE!")
    print("=" * 80)
    print(f"\n📊 Results:")
    print(f"   Total leads discovered: {len(leads)}")
    print(f"   Emails drafted: {len(drafts)}")
    print(f"   \n   CSV file: {output_file}")
    print(f"   Email preview: {email_file}")
    print(f"\n📋 Next Steps:")
    print(f"   1. Open {output_file} to review leads")
    print(f"   2. Edit the 'Status' column to mark which ones to contact")
    print(f"   3. Copy email body text from {email_file}")
    print(f"   4. Send emails manually or via your email client\n")

    return True


def export_to_csv(leads: list[dict], filename: str):
    """Export leads to CSV file."""
    if not leads:
        print(f"  No leads to export.")
        return

    # Select fields for CSV
    fieldnames = [
        "name",
        "email",
        "title",
        "company_name",
        "company_domain",
        "ats",
        "status",
        "email_subject",
        "email_body",
    ]

    with open(filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for lead in leads:
            row = {field: lead.get(field, "") for field in fieldnames}
            writer.writerow(row)

    print(f"     📄 CSV: {filename}")


def export_emails_preview(leads: list[dict], filename: str):
    """Export email drafts for easy preview and copying."""
    with open(filename, "w", encoding="utf-8") as f:
        f.write("=" * 80 + "\n")
        f.write("EMAIL DRAFTS FOR OUTREACH\n")
        f.write("=" * 80 + "\n\n")

        for i, lead in enumerate(leads, 1):
            if not lead.get("email_subject"):
                continue

            f.write(f"[{i}] {lead['name']} @ {lead['company_name']}\n")
            f.write(f"     Email: {lead['email']}\n")
            f.write(f"     Title: {lead['title']}\n")
            f.write(f"     ATS: {lead['ats']}\n")
            f.write("-" * 80 + "\n")
            f.write(f"Subject: {lead['email_subject']}\n")
            f.write("-" * 80 + "\n")
            f.write(lead["email_body"] + "\n")
            f.write("=" * 80 + "\n\n")

    print(f"     📧 Emails: {filename}")


def main():
    parser = argparse.ArgumentParser(
        description="Simple lead generation workflow (no Google Sheets, no OAuth)"
    )
    parser.add_argument(
        "--max-leads",
        type=int,
        default=10,
        help="Max leads to discover (default: 10)",
    )
    parser.add_argument(
        "--output",
        type=str,
        default=None,
        help="Output CSV filename",
    )

    args = parser.parse_args()
    config = Config()

    try:
        success = run_workflow(
            config,
            max_leads=args.max_leads,
            output_file=args.output,
        )
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n⚠️  Workflow interrupted by user.")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
