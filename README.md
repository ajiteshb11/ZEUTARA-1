<<<<<<< HEAD
# Zeutara — Company Intelligence Brief Generator

> **Deliverable 3** of the Zeutara Analyst Screening Assignment.
> The most load-bearing component of the BD pipeline, prototyped end-to-end.

---

## What This Is

Before every diagnostic call, Zeutara sends the prospect a **personalized one-page intelligence brief** about their own company. The brief shows the founder that Zeutara already understands their execution gap — before a single word is spoken on the call.

This prototype automates that process. You enter a company name and a few signals, Claude generates the brief in ~20 seconds, and you get a live webpage you can send to the prospect or use as your own pre-call prep. There is also a **private analyst notes section** on every brief — for adding call prep, red flags, or follow-up ideas.

**What Claude generates per brief:**
- Company snapshot (what they do, stage, scale)
- Execution gap diagnosis (where they're likely breaking, based on stage + signal)
- A relevant Zeutara insight for this company's specific problem
- Three diagnostic questions to ask on the call
- A data confidence note (honest about what is inferred vs. known)

---

## Stack

| Layer | Tool |
|-------|------|
| Web framework | Python / Flask |
| Templating | Jinja2 |
| AI | Anthropic API (`claude-sonnet-4-20250514`) via raw HTTP — no SDK required |
| Storage | In-memory (dict) — resets on restart |
| Dependencies | `flask`, `requests` (standard library HTTP used for Anthropic calls) |

No database. No build step. No Docker. Clone and run.

---

## Setup — Under 5 Minutes

### 1. Clone the repo

```bash
git clone https://github.com/YOUR_USERNAME/zeutara-brief.git
cd zeutara-brief
```

### 2. Install dependencies

```bash
pip install flask
```

That's it. The Anthropic API is called via Python's standard `urllib` — no SDK needed.

### 3. Set your API key

Get a key at [console.anthropic.com](https://console.anthropic.com).

```bash
# Mac / Linux
export ANTHROPIC_API_KEY=sk-ant-...

# Windows (PowerShell)
$env:ANTHROPIC_API_KEY="sk-ant-..."
```

### 4. Run

```bash
python app.py
```

Open **http://localhost:5000** in your browser.

---

## How to Use It

1. **Fill in the form** — company name (required), industry, stage, headcount, call date, and the intent signal that triggered your outreach (e.g. "Posted first GTM hire").
2. **Add optional context** — paste in their LinkedIn About section, a product description, recent funding news, anything you know.
3. **Click Generate Brief** — Claude takes 15–30 seconds.
4. **Brief opens** at a unique URL (e.g. `/brief/a3f8c21b`). This URL is shareable — you can send it to the prospect directly, or use it as your own call prep page.
5. **Add analyst notes** in the yellow section at the bottom. Hit **Save Notes** (or `Cmd+S` / `Ctrl+S`). Notes persist for the session.
6. **Print to PDF** using the button in the top-right — clean layout, notes included.

---

## Project Structure

```
zeutara-brief/
├── app.py                  # Flask app, routing, Claude API call, brief logic
└── templates/
    ├── index.html          # Brief generation form
    ├── brief.html          # Generated brief view + analyst notes section
    ├── all_briefs.html     # Session dashboard (all generated briefs)
    └── error.html          # Error page
```

---

## What It Does Not Do

This is a scoped prototype. The following are explicitly out of scope:

- **No persistent storage** — briefs live in memory and are lost on server restart. Production version uses a database (Postgres or SQLite) or Redis.
- **No authentication** — any URL is publicly accessible. Production version adds a login layer so only Zeutara analysts can generate and view briefs.
- **No real data enrichment** — the brief is generated from form inputs + Claude's inference, not from live Apollo/Crunchbase API calls. The production version pulls enriched company data automatically from the pipeline.
- **No email delivery** — in the full pipeline, the brief URL is emailed to the prospect 24 hours before the call via an n8n workflow trigger. That automation is not wired here.
- **No multi-user support** — brief store is a single in-process dict. Production version is multi-tenant.

---

## If I Had Two More Days

In order of leverage:

1. **Wire the Anthropic API call in `app.py` to also fetch live data** from Apollo.io (enrichment) and PhantomBuster (job posting data) before generating the brief — so the analyst doesn't have to fill in the form manually. The pipeline drops a company into the app, the app enriches it, Claude writes the brief. Zero human input.

2. **Add SQLite persistence** (10 lines of code) so briefs survive restarts and accumulate as a searchable library.

3. **Add the n8n webhook endpoint** — a `/webhook/new-lead` route that accepts a JSON payload from n8n, auto-generates the brief, and returns the URL. This closes the automation loop: signal detected → enrichment → brief generated → URL emailed to prospect, all without a human touching the keyboard.

4. **Add a "send to prospect" button** that emails the brief URL to the founder via a configured SMTP account or SendGrid — with a one-line message: "Here's what we'll cover on Thursday."

5. **Add brief versioning** — let the analyst regenerate a brief with different context and compare versions before sending.

---

## AI Tools Used

Per the Zeutara brief's transparency requirement:

- **Claude (Anthropic claude.ai)** — used to help structure the Flask app architecture, write and debug the Jinja2 templates, and refine the system prompt that generates the brief content. All logic reviewed and tested by hand.
- **GitHub Copilot** — used for autocomplete on boilerplate HTML/CSS. All generated code reviewed line by line.

---

*Built for the Zeutara Analyst Screening Assignment, May 2026.*
=======
# AjiConsulting
>>>>>>> b7b1bcc4e73e64d8d93777c6a79c2a99c2d3e65e
