#!/usr/bin/env python3
"""
Lead Generation & Outreach Workflow
====================================
Usage:
  python main.py scrape                   Discover TA leads via Apollo.io → enrich → store in Sheets → draft emails
  python main.py scrape --max-leads 10    Collect 10 leads (default: 25)
  python main.py send                     Send all APPROVED rows from Google Sheets
  python main.py status                   Print a count of leads by status
"""
import argparse
import sys
import time

from config import Config
from apollo_lead_source import ApolloLeadSource
from enrichment import LeadEnricher
from sheets_manager import SheetsManager
from email_drafter import EmailDrafter
from email_sender import EmailSender


# ──────────────────────────────────────────────────────────────────────────────
# Helpers
# ──────────────────────────────────────────────────────────────────────────────

def _banner(title: str) -> None:
    print(f"\n{'=' * 60}")
    print(f"  {title}")
    print(f"{'=' * 60}")


def _sheet_url(config: Config) -> str:
    return f"https://docs.google.com/spreadsheets/d/{config.GOOGLE_SHEETS_ID}"


# ──────────────────────────────────────────────────────────────────────────────
# Scrape phase
# ──────────────────────────────────────────────────────────────────────────────

def run_scrape(config: Config, args: argparse.Namespace) -> None:
    max_leads = args.max_leads or config.MAX_LEADS

    # ── Step 1: Apollo.io lead discovery ──────────────────────────────────
    _banner("STEP 1 / 4 — Apollo.io Lead Discovery")
    print(f"  Searching: US-based Talent Acquisition professionals")
    print(f"  Max leads: {max_leads}")

    source = ApolloLeadSource(config)
    leads = source.get_leads(max_results=max_leads)

    if not leads:
        print(
            "\n  No leads returned.\n"
            "  Check that APOLLO_API_KEY is set correctly in .env.\n"
            "  Get your key at: app.apollo.io → Settings → Integrations → API"
        )
        sys.exit(1)

    # ── Step 2: Enrichment (ATS detection) ───────────────────────────────
    # Email and domain are already populated by Hunter.io — only ATS runs here.
    _banner("STEP 2 / 4 — Enriching Leads (ATS Detection)")

    enricher = LeadEnricher(config)
    for i, lead in enumerate(leads):
        name = lead.get("name", "Unknown")
        company = lead.get("company_name", "Unknown")
        print(f"  [{i + 1}/{len(leads)}] {name} @ {company}")
        enricher.enrich(lead)
        email_status = f"✓ {lead['email']}" if lead.get("email") else "✗ no email"
        ats_status = lead.get("ats") or "unknown ATS"
        hc = lead.get("headcount") or "?"
        print(f"           email={email_status}  ATS={ats_status}  headcount={hc}")
        time.sleep(0.3)  # gentle rate limit

    emails_found = sum(1 for l in leads if l.get("email"))
    print(f"\n  ✓ Enrichment complete — emails found: {emails_found}/{len(leads)}")

    # ── Step 3: Store in Google Sheets ────────────────────────────────────
    _banner("STEP 3 / 4 — Storing in Google Sheets")
    sheets = SheetsManager(config)
    added = sheets.add_leads(leads)
    print(f"  ✓ {added} new rows added (duplicates skipped)")
    print(f"  Sheet: {_sheet_url(config)}")

    # ── Step 4: Draft personalized emails ────────────────────────────────
    _banner("STEP 4 / 4 — Drafting Personalized Emails (GPT-4o)")
    leads_with_email = [l for l in leads if l.get("email")]

    if not leads_with_email:
        print(
            "  No leads have an email address — skipping draft step.\n"
            "  Add a Hunter.io API key to enable email finding."
        )
    else:
        drafter = EmailDrafter(config)
        drafts = drafter.draft_all(leads_with_email)
        sheets.add_drafts(drafts)
        print(f"\n  ✓ {len(drafts)} email drafts written to Google Sheets")

    # ── Done — instruct user ──────────────────────────────────────────────
    print(f"""
{'=' * 60}
  ACTION REQUIRED — Your approval is needed before sending
{'=' * 60}

  1. Open your Google Sheet:
     {_sheet_url(config)}

  2. Review the "Email Subject" and "Email Body" columns.
     Edit any draft you want to tweak.

  3. For each email you approve, change the "Status" column
     value from  PENDING_REVIEW  →  APPROVED

  4. When ready, run:
     python main.py send

{'=' * 60}
""")


# ──────────────────────────────────────────────────────────────────────────────
# Send phase
# ──────────────────────────────────────────────────────────────────────────────

def run_send(config: Config, _args: argparse.Namespace) -> None:
    _banner("SEND — Sending Approved Emails")

    sheets = SheetsManager(config)
    approved = sheets.get_approved_leads()

    if not approved:
        print(
            "  No rows with Status=APPROVED found.\n\n"
            f"  Open your sheet and approve drafts first:\n"
            f"  {_sheet_url(config)}"
        )
        return

    print(f"  Found {len(approved)} approved email(s).\n")
    for lead in approved:
        print(f"    • {lead.get('Name', '?')} <{lead.get('Email', '?')}> — {lead.get('Company', '?')}")

    confirm = input(f"\n  Send {len(approved)} email(s) now? (yes / no): ").strip().lower()
    if confirm not in ("yes", "y"):
        print("  Cancelled.")
        return

    sender = EmailSender(config)

    def on_sent(lead: dict) -> None:
        sheets.mark_sent(lead["_row"])
        print(f"  ✓ Sent  → {lead.get('Name')} <{lead.get('Email')}>")

    def on_failed(lead: dict, reason: str) -> None:
        sheets.mark_failed(lead["_row"], reason)
        print(f"  ✗ Failed → {lead.get('Name')} <{lead.get('Email')}>: {reason}")

    sent, failed = sender.send_batch(approved, on_sent=on_sent, on_failed=on_failed)

    print(f"\n{'=' * 60}")
    print(f"  Done — {sent} sent, {failed} failed")
    print(f"  Results logged in your sheet: {_sheet_url(config)}")
    print(f"{'=' * 60}\n")


# ──────────────────────────────────────────────────────────────────────────────
# Status phase
# ──────────────────────────────────────────────────────────────────────────────

def run_status(config: Config, _args: argparse.Namespace) -> None:
    _banner("STATUS — Lead Summary")
    sheets = SheetsManager(config)
    summary = sheets.get_status_summary()
    total = sum(summary.values())
    print(f"  Total leads tracked: {total}\n")
    for status, count in sorted(summary.items()):
        bar = "█" * min(count, 40)
        print(f"  {status:<20} {count:>4}  {bar}")
    print(f"\n  Sheet: {_sheet_url(config)}\n")


# ──────────────────────────────────────────────────────────────────────────────
# Entry point
# ──────────────────────────────────────────────────────────────────────────────

def main() -> None:
    parser = argparse.ArgumentParser(
        description="Lead Generation & Outreach Workflow",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    # scrape
    scrape_parser = subparsers.add_parser(
        "scrape", help="Discover TA leads via Hunter.io, enrich, store in Sheets, draft emails"
    )
    scrape_parser.add_argument(
        "--max-leads",
        type=int,
        default=None,
        dest="max_leads",
        help="Max leads to collect total (overrides MAX_LEADS in .env)",
    )

    # send
    subparsers.add_parser("send", help="Send approved emails from Google Sheets")

    # status
    subparsers.add_parser("status", help="Print lead status summary")

    args = parser.parse_args()

    config = Config()
    try:
        config.validate()
    except (ValueError, FileNotFoundError) as e:
        print(f"\nConfiguration error:\n  {e}\n")
        sys.exit(1)

    dispatch = {
        "scrape": run_scrape,
        "send": run_send,
        "status": run_status,
    }
    dispatch[args.command](config, args)


if __name__ == "__main__":
    main()
