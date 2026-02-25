"""
Email drafter using OpenAI GPT-4o.

Writes a short, warm, peer-to-peer outreach email for each lead.
The email:
  - Is NOT a sales pitch
  - Comments on a recent hiring post or hiring activity
  - Asks to connect and exchange thoughts
  - Never mentions a product, service, or demo
  - Sounds like it came from a fellow industry professional
"""
import json
from openai import OpenAI
from config import Config

MODEL = "gpt-4o"


class EmailDrafter:
    def __init__(self, config: Config):
        self.client = OpenAI(api_key=config.OPENAI_API_KEY)
        self.config = config

    def draft(self, lead: dict) -> dict:
        """Draft a personalized email for one lead. Returns draft dict."""
        subject, body = self._generate(lead)
        return {
            "id": lead.get("id", ""),
            "email": lead.get("email", ""),
            "name": lead.get("name", ""),
            "subject": subject,
            "body": body,
        }

    def draft_all(self, leads: list[dict]) -> list[dict]:
        """Draft emails for all leads that have an email address."""
        drafts = []
        skipped = 0
        for i, lead in enumerate(leads):
            if not lead.get("email"):
                skipped += 1
                continue
            name = lead.get("name", "Unknown")
            company = lead.get("company_name", "Unknown")
            print(f"  [{i + 1}/{len(leads)}] Drafting for {name} @ {company}")
            draft = self.draft(lead)
            drafts.append(draft)
        if skipped:
            print(f"  Skipped {skipped} lead(s) with no email address.")
        return drafts

    # ------------------------------------------------------------------
    # Private
    # ------------------------------------------------------------------

    def _generate(self, lead: dict) -> tuple[str, str]:
        system_prompt = self._build_system_prompt()
        user_prompt = self._build_user_prompt(lead)

        response = self.client.chat.completions.create(
            model=MODEL,
            temperature=0.85,
            max_tokens=600,
            response_format={"type": "json_object"},
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        )

        raw = response.choices[0].message.content or "{}"
        try:
            parsed = json.loads(raw)
        except json.JSONDecodeError:
            parsed = {}

        subject = parsed.get("subject", f"Quick thought on hiring at {lead.get('company_name', 'your company')}")
        body = parsed.get("body", raw)
        return subject, body

    def _build_system_prompt(self) -> str:
        return f"""You are helping {self.config.SENDER_NAME} ({self.config.SENDER_TITLE} at {self.config.SENDER_COMPANY}) write short, genuine, peer-to-peer outreach emails to Talent Acquisition professionals.

STRICT RULES — violating any of these means the email is rejected:
1. Do NOT pitch any product, service, tool, or company offering. Zero selling.
2. Do NOT use sales language: "I'd love to show you", "schedule a call", "demo", "solution", "help your team", "reach out", "touch base".
3. Do NOT use generic openers like "I hope this email finds you well" or "I came across your profile".
4. The email must sound like it came from a fellow TA industry professional sharing a genuine thought, NOT a vendor.
5. Keep it to 4–6 sentences total. Very brief.
6. The subject line must be casual and specific — not promotional.
7. End with a soft, low-pressure ask to connect or swap notes — that's it.

OUTPUT: Return only a JSON object with exactly two keys: "subject" (string) and "body" (plain text string, no HTML)."""

    def _build_user_prompt(self, lead: dict) -> str:
        name = lead.get("name", "there")
        first_name = lead.get("first_name") or name.split()[0]
        company = lead.get("company_name", "their company")
        title = lead.get("title", "Talent Acquisition")
        ats = lead.get("ats", "")
        headcount = lead.get("headcount", "")
        recent_activity = lead.get("recent_activity", "")
        open_roles = lead.get("open_roles", "")

        # Build context snippets only if data exists
        ats_line = f"Their company uses {ats} as their ATS." if ats and ats != "Unknown" else ""
        headcount_line = f"The company has roughly {headcount} employees." if headcount else ""
        roles_line = f"They're currently hiring for: {open_roles}." if open_roles else ""
        activity_line = (
            f"Their recent LinkedIn activity or bio: \"{recent_activity[:400]}\""
            if recent_activity
            else "No recent post data available — infer from their title and company context."
        )

        context_block = "\n".join(filter(None, [ats_line, headcount_line, roles_line]))

        return f"""Write a personalized outreach email FROM {self.config.SENDER_NAME} TO {name} ({title} at {company}).

Lead context:
{context_block}
{activity_line}

The email should:
- Open with a specific, genuine observation about their recent hiring post, a role they're hiring for, or their company's growth stage
- Share a brief, authentic opinion or insight as a peer — NOT as an expert trying to help them
- Close with a casual ask to connect or swap notes
- Address them by first name: {first_name}

Return JSON: {{"subject": "...", "body": "..."}}"""
