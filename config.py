import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    # Apollo.io (required — lead discovery by job title, no domain list needed)
    APOLLO_API_KEY: str = os.getenv("APOLLO_API_KEY", "")

    # Hunter.io (optional — email finding fallback in enrichment.py)
    HUNTER_API_KEY: str = os.getenv("HUNTER_API_KEY", "")

    # Apify (optional — for future LinkedIn scraping via linkedin_scraper.py)
    APIFY_API_KEY: str = os.getenv("APIFY_API_KEY", "")
    LINKEDIN_SESSION_COOKIE: str = os.getenv("LINKEDIN_SESSION_COOKIE", "")

    # OpenAI
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")

    # Google
    GOOGLE_SHEETS_ID: str = os.getenv("GOOGLE_SHEETS_ID", "")
    GOOGLE_CREDENTIALS_FILE: str = os.getenv(
        "GOOGLE_CREDENTIALS_FILE", "credentials/google_oauth_credentials.json"
    )
    GOOGLE_TOKEN_FILE: str = os.getenv(
        "GOOGLE_TOKEN_FILE", "credentials/google_token.json"
    )

    # Sender identity
    SENDER_NAME: str = os.getenv("SENDER_NAME", "")
    SENDER_EMAIL: str = os.getenv("SENDER_EMAIL", "")
    SENDER_TITLE: str = os.getenv("SENDER_TITLE", "")
    SENDER_COMPANY: str = os.getenv("SENDER_COMPANY", "")

    # Search — default 25 to match Apollo free tier per-run limit
    MAX_LEADS: int = int(os.getenv("MAX_LEADS", "25"))

    def validate(self) -> None:
        required = {
            "APOLLO_API_KEY": self.APOLLO_API_KEY,
            "OPENAI_API_KEY": self.OPENAI_API_KEY,
            "GOOGLE_SHEETS_ID": self.GOOGLE_SHEETS_ID,
            "SENDER_NAME": self.SENDER_NAME,
            "SENDER_EMAIL": self.SENDER_EMAIL,
        }
        missing = [k for k, v in required.items() if not v]
        if missing:
            raise ValueError(
                f"Missing required .env variables: {', '.join(missing)}\n"
                f"Copy .env.example to .env and fill in the values."
            )
        if not os.path.exists(self.GOOGLE_CREDENTIALS_FILE):
            raise FileNotFoundError(
                f"Google credentials file not found: {self.GOOGLE_CREDENTIALS_FILE}\n"
                "Download your OAuth2 client JSON from Google Cloud Console and place it there."
            )
