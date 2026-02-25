"""
Apollo.io lead source — finds US-based Talent Acquisition leads by job title
across ALL companies, no domain list required.

Uses Apollo.io's people-search API:
  POST https://api.apollo.io/v1/mixed_people/search

Free tier: unlimited people searches; ~60 email unlocks/month.
Missing emails fall back to Hunter.io in enrichment.py.

Sign up: https://app.apollo.io
API key: app.apollo.io → Settings → Integrations → API
"""
import time
import requests
from config import Config

APOLLO_SEARCH_URL = "https://api.apollo.io/v1/mixed_people/search"
REQUEST_TIMEOUT = 15

# Job titles Apollo will search for — covers the full TA/recruiting spectrum
TA_PERSON_TITLES = [
    "talent acquisition",
    "head of talent",
    "director of talent acquisition",
    "VP of talent acquisition",
    "talent acquisition manager",
    "talent acquisition partner",
    "talent acquisition specialist",
    "director of recruiting",
    "head of recruiting",
    "recruiting manager",
    "recruiting lead",
    "recruiter",
    "technical recruiter",
    "senior recruiter",
    "talent partner",
    "people operations",
    "chief people officer",
]


class ApolloLeadSource:
    def __init__(self, config: Config):
        self.config = config
        self.api_key = config.APOLLO_API_KEY

    def get_leads(self, max_results: int = 25) -> list[dict]:
        """
        Search Apollo.io for US-based TA professionals.
        Returns up to max_results normalized lead dicts.
        Paginates automatically if max_results > 25.
        """
        all_leads: list[dict] = []
        page = 1
        per_page = min(max_results, 25)  # Apollo max per_page is 25 on free tier

        while len(all_leads) < max_results:
            batch = self._search_page(page=page, per_page=per_page)
            if not batch:
                break

            all_leads.extend(batch)
            page += 1

            if len(batch) < per_page:
                break  # last page — no more results

            if len(all_leads) < max_results:
                time.sleep(0.5)  # polite rate limiting between pages

        result = all_leads[:max_results]
        print(f"  ✓ {len(result)} TA leads found via Apollo.io")
        return result

    # ------------------------------------------------------------------
    # Apollo API call
    # ------------------------------------------------------------------

    def _search_page(self, page: int, per_page: int) -> list[dict]:
        payload = {
            "person_titles": TA_PERSON_TITLES,
            "person_locations": ["United States"],
            "page": page,
            "per_page": per_page,
        }

        try:
            resp = requests.post(
                APOLLO_SEARCH_URL,
                json=payload,
                headers={
                    "Content-Type": "application/json",
                    "Cache-Control": "no-cache",
                    "x-api-key": self.api_key,
                },
                timeout=REQUEST_TIMEOUT,
            )
        except requests.RequestException as e:
            print(f"  Apollo.io request error: {e}")
            return []

        if resp.status_code == 401:
            print("  Apollo.io: Invalid or missing API key. Check APOLLO_API_KEY in .env.")
            return []
        if resp.status_code == 422:
            print(f"  Apollo.io: Validation error — {resp.text[:200]}")
            return []
        if resp.status_code == 429:
            print("  Apollo.io: Rate limit hit — pausing 15s...")
            time.sleep(15)
            return []
        if resp.status_code != 200:
            print(f"  Apollo.io returned status {resp.status_code}: {resp.text[:200]}")
            return []

        people = resp.json().get("people", [])
        return [self._normalize(p) for p in people if p]

    # ------------------------------------------------------------------
    # Normalization — output matches the same dict format as
    # hunter_lead_source.py so all downstream code is unchanged
    # ------------------------------------------------------------------

    def _normalize(self, person: dict) -> dict:
        first = (person.get("first_name") or "").strip()
        last = (person.get("last_name") or "").strip()
        name = (person.get("name") or f"{first} {last}").strip()

        org = person.get("organization") or {}
        company_name = (org.get("name") or "").strip()
        company_domain = (org.get("primary_domain") or "").strip()

        # Headcount: Apollo returns an integer estimate
        headcount_raw = org.get("estimated_num_employees")
        headcount = str(headcount_raw) if headcount_raw else ""

        # Location: combine city + state when available
        city = (person.get("city") or "").strip()
        state = (person.get("state") or "").strip()
        location = ", ".join(filter(None, [city, state]))

        # Email: present if Apollo has indexed it (free tier may omit some)
        email = (person.get("email") or "").strip()
        # Ignore placeholder masked emails like "email@domain.com" patterns
        if email and email.startswith("email@"):
            email = ""

        # ID: prefer email (unique), fall back to LinkedIn profile slug
        linkedin_url = (person.get("linkedin_url") or "").strip()
        lead_id = email or linkedin_url.rstrip("/").split("/")[-1] or name

        return {
            "id": lead_id,
            "name": name,
            "first_name": first,
            "last_name": last,
            "title": (person.get("title") or "").strip(),
            "linkedin_url": linkedin_url,
            "location": location,
            "company_name": company_name,
            "company_linkedin_url": "",
            "headcount": headcount,
            "recent_activity": "",   # not available from Apollo search
            "open_roles": "",
            # Pre-filled — enrichment.py will skip these if set
            "email": email,
            "company_domain": company_domain,
            "ats": "",               # filled by enrichment.py
        }
