# 🚀 Lead Generation Automation System build with claude

An AI-powered lead generation and outreach automation system designed to scrape, enrich, and contact high-quality leads using multiple data sources and email workflows.

---

## 📌 Overview

This project automates the entire lead generation pipeline:

1. 🔍 Extract leads from platforms (Apollo, Hunter, LinkedIn)
2. 🧠 Enrich lead data (emails, company info, etc.)
3. ✉️ Generate personalized emails
4. 📤 Send automated outreach campaigns
5. 📊 Manage and track leads locally

---

## ⚙️ Features

- ✅ Multi-source lead scraping (Apollo, Hunter, LinkedIn)
- ✅ Email enrichment & validation
- ✅ AI-powered email drafting
- ✅ Automated email sending system
- ✅ Google authentication integration
- ✅ Local database for lead storage
- ✅ Modular workflow system
- ✅ Easy-to-extend architecture

---

## 📂 Project Structure

```

lead-gen/
│
├── auth.py                  # Authentication handling
├── authorize_google.py     # Google OAuth setup
├── get_auth_token.py       # Token generation
│
├── apollo_lead_source.py   # Apollo scraping
├── hunter_lead_source.py   # Hunter scraping
├── linkedin_scraper.py     # LinkedIn scraping
│
├── enrichment.py           # Lead enrichment logic
├── email_drafter.py        # AI email generation
├── email_sender.py         # Email sending system
│
├── local_database.py       # Local lead storage
├── sheets_manager.py       # Google Sheets integration
│
├── workflow_simple.py      # Basic workflow
├── run_local_workflow.py   # Run automation locally
│
├── config.py               # Configuration settings
├── diagnose.py             # Debugging & diagnostics
│
├── .env.example            # Environment variables template
├── LOCAL_SETUP_GUIDE.md   # Setup instructions
└── README.md

````

---

## 🛠️ Setup Instructions

### 1. Clone the Repository
```bash
git clone https://github.com/your-username/lead-gen.git
cd lead-gen
````

---

### 2. Create Virtual Environment

```bash
python -m venv venv
source venv/bin/activate  # Mac/Linux
venv\Scripts\activate     # Windows
```

---

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

---

### 4. Setup Environment Variables

Create a `.env` file using:

```
cp .env.example .env
```

Add your API keys:

* Apollo API Key
* Hunter API Key
* Google Credentials
* Email SMTP credentials

---

### 5. Run the Workflow

```bash
python run_local_workflow.py
```

---

## 🔄 Workflow Explanation

1. **Lead Extraction**

   * Pulls leads from Apollo, Hunter, LinkedIn

2. **Enrichment**

   * Adds missing emails & company data

3. **Email Drafting**

   * Generates personalized outreach messages

4. **Sending**

   * Sends emails automatically

5. **Storage**

   * Saves leads in local DB / Google Sheets

---

## 📈 Use Cases

* 🔥 Cold email outreach campaigns
* 📊 B2B lead generation
* 🤖 AI-powered sales automation
* 🚀 Agency client acquisition systems

---

## ⚠️ Disclaimer

This project is for educational and ethical use only.
Ensure compliance with:

* GDPR
* CAN-SPAM
* Platform terms (LinkedIn, Apollo, etc.)

---

## 🧠 Future Improvements

* CRM integration (GoHighLevel, HubSpot)
* WhatsApp outreach automation
* AI lead scoring
* Campaign analytics dashboard

---

## 👤 Author

**Hammad Khan**
AI Automation & Lead Generation Systems

---

## ⭐ If you find this useful

Give this repo a star ⭐ and share it!

```

---

# 🧠 Why This README is Powerful

- Makes your project look **agency-level**
- Builds **credibility instantly**
- Helps you **sell this as a product/service**

---

# 🚀 Next Move (Important)

Use this repo as:
> **Proof when pitching ₹30K–₹50K AI systems**

---

If you want next:
I can help you turn this into  
👉 **a sellable SaaS or ₹1L/month AI agency offer**
```
