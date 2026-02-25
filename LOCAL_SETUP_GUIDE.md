# Google Sheets Lead Generation Workflow — Local Setup Guide

## Overview

This workflow runs on your **local computer** and stores everything in Google Sheets. It's a complete lead generation and email outreach pipeline:

1. **Discover** leads from Hunter.io
2. **Enrich** with company info and ATS detection
3. **Draft emails** using GPT-4o
4. **Store in Google Sheets** for review
5. **Send emails** after approval

---

## ✅ Prerequisites

- Python 3.10+ installed on your machine
- Internet connection
- Google account (for Gmail and Google Sheets access)

---

## 📥 Step 1: Download the Workflow

All workflow files are ready in your workspace folder:
- `lead_gen_workflow/` - Complete workflow directory
- `.env` - Pre-configured with API keys
- `companies.txt` - Target company domains
- Other Python modules

**Download these to your local machine.**

---

## 🔧 Step 2: Install Dependencies (Local Machine)

On your local computer:

```bash
cd lead_gen_workflow
pip install -r requirements.txt
```

This installs:
- OpenAI (GPT-4o for email drafting)
- Hunter.io integration
- Google Sheets & Gmail APIs
- Other required packages

---

## 🔐 Step 3: Google Authorization (First Time Only)

This is the **one-time setup** that must run on your local machine because it needs browser access.

### On your local computer:

```bash
cd lead_gen_workflow
python main.py scrape
```

**What happens:**
1. ⏳ Starts lead discovery
2. 🌐 **Browser opens automatically** → Google login page
3. 🔑 Sign in with your Google account
4. ✅ Click "Allow" to authorize:
   - Google Sheets access (to store leads)
   - Gmail access (to send emails)
5. ✓ Token automatically saved to `credentials/google_token.json`
6. 📊 Leads appear in your Google Sheet

**Google Sheets URL:**
```
https://docs.google.com/spreadsheets/d/1UXtJ60P2O7hbDRBv8-UGxYCHV-11T9CFoS36xYO1_v4/edit
```

---

## ✨ Once Authorization is Complete

You have **two options**:

### **Option A: Continue on Local Machine**

Keep running commands on your local computer:

```bash
# Check your leads status
python main.py status

# Send approved emails (after you approve in Google Sheet)
python main.py send

# Discover more leads from other companies
# (just edit companies.txt and run scrape again)
```

### **Option B: Run on Server (After Authorization)**

Once the token is saved locally, you can copy `credentials/google_token.json` to any server and the workflow will work there too without needing re-authorization.

---

## 📊 Using Google Sheets

### After running `python main.py scrape`:

Your leads appear in this Google Sheet:
https://docs.google.com/spreadsheets/d/1UXtJ60P2O7hbDRBv8-UGxYCHV-11T9CFoS36xYO1_v4/edit

**Columns you'll see:**
- **Name** - Contact name
- **Email** - Contact email
- **Title** - Job title
- **Company Name** - Company
- **Email Subject** - Auto-drafted subject line
- **Email Body** - Auto-drafted email body
- **Status** - Set to "APPROVED" to send

### To Send Emails:

1. Open Google Sheet
2. For each email you want to send:
   - Review the draft
   - Edit if needed
   - Change **Status** column to `APPROVED`
3. Back in terminal, run:
   ```bash
   python main.py send
   ```
4. Script asks: "Send X email(s)? (yes/no)"
5. Type `yes` to confirm
6. **Emails sent automatically via your Gmail account!**
7. Sheet updates with `Status = SENT` and timestamp

---

## ⚙️ Configuration

All settings are already configured in `.env`:

```
HUNTER_API_KEY=afe1229ae991b888bbf83784edaf3a100e4735e7
OPENAI_API_KEY=sk-proj-[your-key]
GOOGLE_SHEETS_ID=1UXtJ60P2O7hbDRBv8-UGxYCHV-11T9CFoS36xYO1_v4

SENDER_NAME=Hammad khan
SENDER_EMAIL=hammadnaazkhan@gmail.com
SENDER_TITLE=Talent Acquisition Specialist
SENDER_COMPANY=ABC Tech Solutions
```

**To customize:**
- Edit `companies.txt` to change target companies
- Edit `.env` to change sender info or API keys
- Edit `config.py` for advanced settings

---

## 🎯 Complete Workflow Steps

### **First Time (Local Computer):**
```bash
cd lead_gen_workflow
python main.py scrape --max-leads 10
# → Browser opens → Authorize → Done!
# → Leads in Google Sheet
```

### **Review & Approve (Google Sheets):**
1. Open: https://docs.google.com/spreadsheets/d/1UXtJ60P2O7hbDRBv8-UGxYCHV-11T9CFoS36xYO1_v4/edit
2. Check email drafts
3. Change Status to "APPROVED" for emails to send

### **Send Emails (Local Computer):**
```bash
python main.py send
# → Shows which emails will be sent
# → Type 'yes' to confirm
# → Emails sent via your Gmail!
# → Sheet updates automatically
```

---

## 📁 Important Files

| File | Purpose |
|------|---------|
| `main.py` | Main workflow orchestrator |
| `.env` | API keys and configuration |
| `companies.txt` | Target company domains |
| `requirements.txt` | Python dependencies |
| `credentials/google_oauth_credentials.json` | Google OAuth client (provided) |
| `credentials/google_token.json` | OAuth token (created after first auth) |

---

## 🆘 Troubleshooting

### "No leads found"
- Check `companies.txt` has at least one domain
- Check Hunter.io API key in `.env`
- Check Hunter.io account has searches remaining (25/month free)

### "Browser doesn't open automatically"
- Run from terminal (not IDE)
- Make sure Gmail API is enabled: https://console.cloud.google.com/apis/library

### "Google Sheets not found"
- Check `GOOGLE_SHEETS_ID` in `.env` matches your sheet

### "Gmail: Permission denied"
- Re-run authorization with browser
- Make sure Gmail API is enabled in Google Cloud

### "Email not sending"
- Check Status column is set to "APPROVED"
- Check `SENDER_EMAIL` in `.env` matches your Gmail account

---

## 🚀 Quick Start Summary

```bash
# 1. Download workflow folder to your local machine

# 2. Install dependencies
cd lead_gen_workflow
pip install -r requirements.txt

# 3. First run (authorizes Google)
python main.py scrape

# 4. Review in Google Sheets
# Edit Status to "APPROVED"

# 5. Send emails
python main.py send

# Done! ✅
```

---

## 📞 Support

If you run into issues:
1. Check the `.env` file is filled in correctly
2. Make sure all APIs are enabled in Google Cloud Console
3. Run with `-v` flag for verbose output:
   ```bash
   python main.py scrape -v
   ```

---

**Ready to get started? Download the `lead_gen_workflow/` folder and run on your local machine!** 🎉
