"""
Hunter.io lead source — replaces Apify/LinkedIn scraper for the trial.

Uses Hunter.io's domain-search endpoint to find Talent Acquisition contacts
at a list of target company domains. Each domain search returns contacts
with names, emails, titles, and headcount — all in one API call.

Free tier: 25 domain searches / month.
Each domain in companies.txt = 1 search.

How to configure target companies (pick one):
  Option A — companies.txt file (recommended):
    Add one domain per line. Lines starting with # are ignored.
    Set TARGET_DOMAINS_FILE=companies.txt in .env (or leave as default).

  Option B — .env variable:
    TARGET_DOMAINS=stripe.com,notion.so,figma.com
"""
import os
import time
import requests
from config import Config

HUNTER_DOMAIN_SEARCH_URL = "https://api.hunter.io/v2/domain-search"
REQUEST_TIMEOUT = 12

# Job title keywords that identify Talent Acquisition / Recruiting professionals.
# Case-insensitive substring match against the contact's `position` field.
TA_TITLE_KEYWORDS = [
    "talent acquisition",
    "talent",
    "recruit",
    "sourcing",
    "people ops",
    "head of people",
    "people operations",
    " ta ",          # standalone abbreviation
    "human resources",
    "hr manager",
    "hr director",
    "head of hr",
    "chief people officer",
    "people team",
    "hiring",
    "staffing",
    "employment",
]

# Minimum Hunter.io confidence score (0-100) to include a contact
MIN_CONFIDENCE = 30


class HunterLeadSource:
    def __init__(self, config: Config):
        self.config = config
        self.api_key = config.HUNTER_API_KEY

    def get_leads(self, max_results: int = 50) -> list[dict]:
        """
        Discover TA leads across all configured company domains.
        Returns a flat list of normalized lead dicts, capped at max_results total.
        """
        domains = self._load_domains()
        if not domains:
            print(
                "  No target domains found.\n"
                "  Add domains to companies.txt (one per line) or set TARGET_DOMAINS in .env."
            )
            return []

        print(f"  Loaded {len(domains)} target domain(s)")
        all_leads: list[dict] = []

        for domain in domains:
            if len(all_leads) >= max_results:
                break
            remaining = max_results - len(all_leads)
            leads = self._search_domain(domain, limit=min(remaining, 10))
            all_leads.extend(leads)
            time.sleep(0.5)  # polite rate limiting

        return all_leads[:max_results]

    # ------------------------------------------------------------------
    # Domain list loading
    # ------------------------------------------------------------------

    def _load_domains(self) -> list[str]:
        """
        Load target domains from companies.txt file or TARGET_DOMAINS env var.
        File takes precedence if it exists and is non-empty.
        """
        domains: list[str] = []

        # Try file first
        file_path = self.config.TARGET_DOMAINS_FILE
        if os.path.exists(file_path):
            with open(file_path, "r") as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith("#"):
                        domains.append(line.lower())
            if domains:
                return domains

        # Fall back to env var
        env_domains = self.config.TARGET_DOMAINS
        if env_domains:
            domains = [d.strip().lower() for d in env_domains.split(",") if d.strip()]

        return domains

    # ------------------------------------------------------------------
    # Hunter.io API call
    # ------------------------------------------------------------------

    def _search_domain(self, domain: str, limit: int = 10) -> list[dict]:
        """
        Call Hunter.io domain-search for one domain and return filtered TA leads.
        """
        try:
            resp = requests.get(
                HUNTER_DOMAIN_SEARCH_URL,
                params={
                    "domain": domain,
                    "limit": limit,
                    "api_key": self.api_key,
                },
                timeout=REQUEST_TIMEOUT,
            )
        except requests.RequestException as e:
            print(f"  [{domain}] Request error: {e}")
            return []

        if resp.status_code == 401:
            print(f"  [{domain}] Hunter.io API key is invalid or expired.")
            return []
        if resp.status_code == 429:
            print(f"  [{domain}] Hunter.io rate limit hit — pausing 10s...")
            time.sleep(10)
            return []
        if resp.status_code != 200:
            print(f"  [{domain}] Hunter.io returned status {resp.status_code}")
            return []

        data = resp.json().get("data", {})
        emails = data.get("emails", [])
        company_name = data.get("organization", domain)
        headcount = data.get("company_size", "")

        ta_leads = [
            e for e in emails
            if self._is_ta_contact(e)
        ]

        print(
            f"  [{domain}]  {len(emails)} contacts found "
            f"→ {len(ta_leads)} TA contacts kept  |  company: {company_name}"
        )

        return [self._normalize(contact, domain, company_name, headcount) for contact in ta_leads]

    # ------------------------------------------------------------------
    # Filtering
    # ------------------------------------------------------------------

    def _is_ta_contact(self, contact: dict) -> bool:
        """Return True if this contact looks like a TA/Recruiting professional or relevant decision-maker."""
        if contact.get("confidence", 0) < MIN_CONFIDENCE:
            return False

        position = (contact.get("position") or "").lower()
        if not position:
            return False

        # First check for TA-specific keywords
        if any(kw in position for kw in TA_TITLE_KEYWORDS):
            return True

        # Also include operational/leadership roles who might be involved in hiring or partnerships
        operational_keywords = [
            "operations",
            "manager",
            "director",
            "vice president",
            "vp ",
            "head of",
            "chief",
            "founder",
            "executive",
            "lead",
            "strategist",
        ]
        return any(kw in position for kw in operational_keywords)

    # ------------------------------------------------------------------
    # Normalization
    # ------------------------------------------------------------------

    def _normalize(
        self,
        contact: dict,
        domain: str,
        company_name: str,
        headcount: str,
    ) -> dict:
        first = (contact.get("first_name") or "").strip()
        last = (contact.get("last_name") or "").strip()
        email = (contact.get("value") or "").strip()

        return {
            # Use email as unique ID (no LinkedIn ID available from Hunter)
            "id": email,
            "name": f"{first} {last}".strip(),
            "first_name": first,
            "last_name": last,
            "title": (contact.get("position") or "").strip(),
            "linkedin_url": (contact.get("linkedin") or ""),
            "location": "",         # not provided by Hunter domain-search
            "company_name": company_name,
            "company_linkedin_url": "",
            "headcount": headcount,
            "recent_activity": "",  # not provided by Hunter
            "open_roles": "",
            # Already resolved — enrichment will skip these
            "email": email,
            "company_domain": domain,
            "ats": "",              # filled by enrichment.py
        }
