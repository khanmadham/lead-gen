# Google OAuth Authorization Required

## Current Status

✅ **Lead Discovery:** Successfully completed!
- **10 leads found** from Stripe and Figma
- ✓ Brian Curran @ Stripe
- ✓ Lepi Fishman @ Stripe
- ✓ Annet Unda @ Stripe
- ✓ Kurt Enzinger @ Stripe
- ✓ Srinivas Raju @ Stripe
- ✓ Jeremy Pierre @ Stripe
- ✓ Victoria Williams @ Stripe
- ✓ Christie Lewis @ Stripe
- ✓ Amber Bravo @ Figma
- ✓ Jordan Scott @ Figma

✅ **Enrichment:** Complete
- All emails resolved
- ATS systems detected (Greenhouse for Figma)

⏸️ **Next Step:** Google Sheets Authorization
- The workflow needs to write these leads to Google Sheets
- It also needs Gmail access to send emails

---

## What You Need To Do

The workflow requires **one-time authorization** with Google. Here's how to complete it:

### Option 1: Use Claude in Chrome (Recommended for This Environment)

1. **Visit your Google Sheets document:**
   - Open: https://docs.google.com/spreadsheets/d/1UXtJ60P2O7hbDRBv8-UGxYCHV-11T9CFoS36xYO1_v4/edit

2. **Authorize the workflow:**
   - The spreadsheet will request access to write lead data
   - Click "Allow" to authorize

3. **Start the workflow again:**
   ```bash
   python main.py scrape --max-leads 10
   ```

---

### Option 2: Authorize on Your Local Machine

If you have access to your local computer:

1. **Navigate to the workflow folder:**
   ```bash
   cd lead_gen_workflow
   ```

2. **Run the authorization helper:**
   ```bash
   python get_auth_token.py
   ```

3. **Browser opens automatically:**
   - Sign in with your Google account
   - Grant permissions for:
     - Google Sheets access
     - Gmail sending permissions

4. **Token is saved:**
   - `credentials/google_token.json` is created automatically
   - Copy this file back to your server environment

5. **Run the workflow:**
   ```bash
   python main.py scrape --max-leads 10
   ```

---

## After Authorization

Once authorized, the workflow will:

1. **Store leads in Google Sheets** with these columns:
   - Name, Email, Title, Company
   - Company Domain, ATS System
   - Email Subject, Email Body (auto-drafted)
   - Status (set to "APPROVED" to send)

2. **You can then:**
   - Review the email drafts
   - Edit any that need tweaking
   - Mark "APPROVED" status
   - Send with: `python main.py send`

---

## Troubleshooting

**"Token not found" error:**
- Run authorization again with `python get_auth_token.py`
- Make sure `credentials/google_token.json` exists

**"Gmail: permission denied" error:**
- Check that Gmail API is enabled in Google Cloud Console
- Re-authorize with `python get_auth_token.py`

**"Spreadsheet not found" error:**
- Verify `GOOGLE_SHEETS_ID` in `.env` matches your sheet URL
- Current ID: `1UXtJ60P2O7hbDRBv8-UGxYCHV-11T9CFoS36xYO1_v4`

---

## Next Steps

1. ✅ Leads discovered
2. ✅ Enrichment complete
3. **→ Authorize Google** (You are here)
4. Write to Google Sheets
5. Review email drafts
6. Send approved emails

Let me know once you've completed the authorization!
