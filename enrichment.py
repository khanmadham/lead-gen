"""
Lead enrichment:
  1. find_email()    — Hunter.io email-finder API (falls back gracefully if no key)
  2. find_domain()   — Hunter.io domain-search by company name
  3. detect_ats()    — Scrape company careers page, detect ATS from URL patterns
"""
import time
import requests
from bs4 import BeautifulSoup
from config import Config

# ------------------------------------------------------------------
# Known ATS URL patterns — ordered by most common first
# ------------------------------------------------------------------
ATS_PATTERNS: dict[str, list[str]] = {
    "Greenhouse": ["boards.greenhouse.io", "boards.eu.greenhouse.io", "greenhouse.io/careers"],
    "Lever": ["jobs.lever.co", "lever.co/"],
    "Workday": ["myworkdayjobs.com", "workday.com/en-us/apps/talentmanagement"],
    "iCIMS": ["icims.com"],
    "Taleo": ["taleo.net"],
    "BambooHR": ["bamboohr.com/jobs", "bamboohr.com/careers"],
    "Ashby": ["ashbyhq.com"],
    "Jobvite": ["jobvite.com"],
    "SmartRecruiters": ["smartrecruiters.com"],
    "Rippling": ["rippling.com/jobs"],
    "Breezy HR": ["breezy.hr"],
    "JazzHR": ["jazz.co", "resumeupload.jazz.co"],
    "Recruitee": ["recruitee.com"],
    "Workable": ["apply.workable.com", "workable.com/jobs"],
    "Pinpoint": ["pinpointhq.com"],
    "Personio": ["personio.de/en/jobs", "personio.com/jobs"],
    "Teamtailor": ["teamtailor.com"],
}

CAREER_PAGE_SLUGS = ["/careers", "/jobs", "/join", "/work-with-us", "/open-positions"]
CAREER_SUBDOMAINS = ["careers", "jobs", "apply", "work"]

REQUEST_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    )
}


class LeadEnricher:
    def __init__(self, config: Config):
        self.config = config
        self.hunter_key = config.HUNTER_API_KEY
        self._domain_cache: dict[str, str] = {}

    def enrich(self, lead: dict) -> dict:
        """
        Enrich a single lead dict in-place and return it.
        If the lead already has email and company_domain (e.g. from Hunter.io),
        those steps are skipped — only ATS detection runs.
        """
        company = lead.get("company_name", "")
        first = lead.get("first_name", "")
        last = lead.get("last_name", "")

        # 1. Find company domain (skip if already set by lead source)
        domain = lead.get("company_domain", "")
        if not domain and company:
            domain = self._find_domain(company)
            lead["company_domain"] = domain

        # 2. Find email (skip if already set by lead source)
        if not lead.get("email") and domain and first and last:
            lead["email"] = self._find_email(first, last, domain)

        # 3. Detect ATS from careers page (always run — not provided by any lead source)
        if domain:
            lead["ats"] = self._detect_ats(domain)

        return lead

    # ------------------------------------------------------------------
    # Domain lookup
    # ------------------------------------------------------------------

    def _find_domain(self, company: str) -> str:
        if company in self._domain_cache:
            return self._domain_cache[company]

        domain = ""
        if self.hunter_key:
            domain = self._hunter_domain_search(company)

        self._domain_cache[company] = domain
        return domain

    def _hunter_domain_search(self, company: str) -> str:
        try:
            resp = requests.get(
                "https://api.hunter.io/v2/domain-search",
                params={"company": company, "api_key": self.hunter_key, "limit": 1},
                timeout=10,
                headers=REQUEST_HEADERS,
            )
            if resp.status_code == 200:
                return resp.json().get("data", {}).get("domain", "")
        except requests.RequestException as e:
            print(f"    Hunter domain search error: {e}")
        return ""

    # ------------------------------------------------------------------
    # Email lookup
    # ------------------------------------------------------------------

    def _find_email(self, first: str, last: str, domain: str) -> str:
        if self.hunter_key:
            email = self._hunter_email_finder(first, last, domain)
            if email:
                return email
        return ""

    def _hunter_email_finder(self, first: str, last: str, domain: str) -> str:
        try:
            resp = requests.get(
                "https://api.hunter.io/v2/email-finder",
                params={
                    "domain": domain,
                    "first_name": first,
                    "last_name": last,
                    "api_key": self.hunter_key,
                },
                timeout=10,
                headers=REQUEST_HEADERS,
            )
            if resp.status_code == 200:
                data = resp.json().get("data", {})
                email = data.get("email", "")
                score = data.get("score", 0)
                # Only return if confidence score is decent
                if email and score >= 40:
                    return email
        except requests.RequestException as e:
            print(f"    Hunter email finder error: {e}")
        return ""

    # ------------------------------------------------------------------
    # ATS detection
    # ------------------------------------------------------------------

    def _detect_ats(self, domain: str) -> str:
        """
        Try several career page URLs for the domain.
        Follow redirects and check final URL + page links for ATS patterns.
        """
        candidate_urls = self._build_career_urls(domain)

        for url in candidate_urls:
            try:
                resp = requests.get(
                    url,
                    timeout=8,
                    headers=REQUEST_HEADERS,
                    allow_redirects=True,
                )
                if resp.status_code not in (200, 301, 302):
                    continue

                # Check the final redirect URL itself
                ats = self._match_ats_url(resp.url)
                if ats:
                    return ats

                # Check all <a href> links on the page
                soup = BeautifulSoup(resp.text, "html.parser")
                for tag in soup.find_all(["a", "iframe", "script"], href=True):
                    href = tag.get("href", "")
                    ats = self._match_ats_url(href)
                    if ats:
                        return ats

                # Also check src attributes (embedded job widgets)
                for tag in soup.find_all(["iframe", "script"], src=True):
                    src = tag.get("src", "")
                    ats = self._match_ats_url(src)
                    if ats:
                        return ats

                # Found a responsive careers page — stop trying other URLs
                break

            except requests.RequestException:
                continue
            time.sleep(0.3)

        return "Unknown"

    def _build_career_urls(self, domain: str) -> list[str]:
        urls = []
        for slug in CAREER_PAGE_SLUGS:
            urls.append(f"https://{domain}{slug}")
        for sub in CAREER_SUBDOMAINS:
            urls.append(f"https://{sub}.{domain}")
        return urls

    def _match_ats_url(self, url: str) -> str:
        url_lower = url.lower()
        for ats_name, patterns in ATS_PATTERNS.items():
            for pattern in patterns:
                if pattern in url_lower:
                    return ats_name
        return ""
