"""
LinkedIn lead scraper using the Apify platform.
Actor: apify/linkedin-people-scraper

Searches for US-based Talent Acquisition professionals and returns
normalized lead dicts with name, title, company, location, headcount,
LinkedIn URL, and any recent activity/bio available.
"""
import urllib.parse
from apify_client import ApifyClient
from config import Config

# Apify actor for LinkedIn people search
ACTOR_ID = "apify/linkedin-people-scraper"

# LinkedIn geoUrn for United States
US_GEO_URN = "103644278"


class LinkedInScraper:
    def __init__(self, config: Config = None):
        if config is None:
            config = Config()
        self.client = ApifyClient(config.APIFY_API_KEY)
        self.config = config

    def scrape(
        self,
        keyword: str = "Talent Acquisition",
        location: str = "United States",
        max_leads: int = 25,
    ) -> list[dict]:
        """
        Friendly entry point — mirrors the standalone usage pattern.
        Results are filtered to the US geoUrn; pass a custom keyword to narrow the search.
        """
        print(f"  Location: {location}")
        return self.search_talent_acquisition_leads(
            keywords=keyword,
            max_results=max_leads,
        )

    def search_talent_acquisition_leads(
        self,
        keywords: str,
        max_results: int = 50,
    ) -> list[dict]:
        """
        Search LinkedIn for TA professionals in the US and return normalized leads.
        """
        search_url = self._build_search_url(keywords)
        print(f"  Search URL: {search_url}")

        run_input: dict = {
            "searchUrl": search_url,
            "maxResults": max_results,
            "proxyConfiguration": {"useApifyProxy": True},
        }

        # Add LinkedIn session cookie if provided (improves result quality)
        if self.config.LINKEDIN_SESSION_COOKIE:
            run_input["cookie"] = [
                {"name": "li_at", "value": self.config.LINKEDIN_SESSION_COOKIE}
            ]
        else:
            print(
                "  Warning: No LinkedIn session cookie set. "
                "Results may be limited. See .env.example for instructions."
            )

        print(f"  Starting Apify run (max {max_results} results)...")
        run = self.client.actor(ACTOR_ID).call(run_input=run_input, timeout_secs=600)

        leads = []
        dataset_id = run.get("defaultDatasetId", "")
        if not dataset_id:
            print("  Error: Apify run returned no dataset.")
            return leads

        for item in self.client.dataset(dataset_id).iterate_items():
            lead = self._normalize(item)
            if lead:
                leads.append(lead)

        return leads

    def _build_search_url(self, keywords: str) -> str:
        encoded_keywords = urllib.parse.quote(keywords)
        return (
            f"https://www.linkedin.com/search/results/people/"
            f"?keywords={encoded_keywords}"
            f"&geoUrn=%5B%22{US_GEO_URN}%22%5D"
        )

    def _normalize(self, item: dict) -> dict | None:
        if not item:
            return None

        first_name = item.get("firstName", "").strip()
        last_name = item.get("lastName", "").strip()
        full_name = item.get("fullName", f"{first_name} {last_name}").strip()

        if not full_name or full_name == " ":
            return None

        # Extract current position from positions list
        company_name = ""
        company_linkedin_url = ""
        headcount = ""
        title = item.get("headline", "")

        positions = item.get("positions", {})
        position_history = []
        if isinstance(positions, dict):
            position_history = positions.get("positionHistory", [])
        elif isinstance(positions, list):
            position_history = positions

        if position_history:
            current = position_history[0]
            company_name = current.get("companyName", "")
            company_linkedin_url = current.get("companyUrl", "")
            if not title:
                title = current.get("title", "")

            # Employee count range from LinkedIn company data
            emp_range = current.get("employeeCountRange", "")
            if isinstance(emp_range, dict):
                start = emp_range.get("start", "")
                end = emp_range.get("end", "")
                if start and end:
                    headcount = f"{start}–{end}"
                elif start:
                    headcount = f"{start}+"
            elif isinstance(emp_range, str) and emp_range:
                headcount = emp_range

        # Collect recent activity: summary bio + any recent posts text
        recent_activity = item.get("summary", "")
        recent_posts = item.get("posts", [])
        if recent_posts and isinstance(recent_posts, list):
            latest_post = recent_posts[0]
            post_text = latest_post.get("text", "") if isinstance(latest_post, dict) else ""
            if post_text:
                recent_activity = post_text[:600]

        # Job titles being hired for (from open roles if Apify includes them)
        open_roles = []
        jobs = item.get("jobs", [])
        if isinstance(jobs, list):
            open_roles = [j.get("title", "") for j in jobs[:3] if isinstance(j, dict)]

        return {
            "id": item.get("profileId", item.get("url", full_name).split("/in/")[-1].strip("/")),
            "name": full_name,
            "first_name": first_name,
            "last_name": last_name,
            "title": title,
            "linkedin_url": item.get("url", item.get("profileUrl", "")),
            "location": item.get("location", ""),
            "company_name": company_name,
            "company_linkedin_url": company_linkedin_url,
            "headcount": headcount,
            "recent_activity": recent_activity[:600] if recent_activity else "",
            "open_roles": ", ".join(r for r in open_roles if r),
            # Filled by enrichment step
            "email": item.get("email", ""),
            "company_domain": "",
            "ats": "",
        }


if __name__ == "__main__":
    print("Starting LinkedIn scraper...")

    scraper = LinkedInScraper()

    leads = scraper.scrape(
        keyword="Talent Acquisition",
        location="United States",
        max_leads=25,
    )

    print(f"\nFound {len(leads)} leads\n")

    for lead in leads:
        print(
            f"  {lead['name']:<30} "
            f"{lead['title']:<40} "
            f"{lead['company_name']}"
        )
