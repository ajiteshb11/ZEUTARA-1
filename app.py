"""
Zeutara — Company Intelligence Brief Generator
===============================================
Generates a personalized pre-call intelligence brief for a prospect company
using public data + the Anthropic API.

Usage:
    Create a .env file with:
        ANTHROPIC_API_KEY=your_key_here

    Then run:
        python app.py

    Open:
        http://localhost:5000
"""

import os
import json
import uuid
import re
from datetime import datetime

from anthropic import Anthropic
from flask import Flask, render_template, request, jsonify, redirect, url_for
from dotenv import load_dotenv


# Load environment variables from .env
load_dotenv()

app = Flask(__name__)


# --------------------------------------------------------------------------- #
# In-memory store for briefs keyed by brief_id.
# In production, replace this with a database or Redis.
# --------------------------------------------------------------------------- #
briefs = {}


# --------------------------------------------------------------------------- #
# Anthropic API call using the official SDK
# --------------------------------------------------------------------------- #
def call_claude(system_prompt: str, user_prompt: str, max_tokens: int = 2000) -> str:
    api_key = os.getenv("ANTHROPIC_API_KEY")

    if not api_key:
        raise ValueError("ANTHROPIC_API_KEY environment variable not set.")

    client = Anthropic(api_key=api_key)

    message = client.messages.create(
        model="claude-sonnet-4-5",
        max_tokens=max_tokens,
        system=system_prompt,
        messages=[
            {
                "role": "user",
                "content": user_prompt,
            }
        ],
    )

    return message.content[0].text


# --------------------------------------------------------------------------- #
# Brief generation prompt
# --------------------------------------------------------------------------- #
SYSTEM_PROMPT = """You are a senior analyst at Zeutara, a growth-strategy and execution-architecture firm.
Your job is to produce a concise, sharp Company Intelligence Brief before a diagnostic call with a founder.

The brief must:
- Be written in plain, direct language — no buzzwords, no fluff
- Show genuine understanding of where early-stage companies typically break
- Position Zeutara as already familiar with the company's situation
- Include exactly the sections requested, with clear headings
- Be honest: if data is limited, say so briefly and move on

You respond ONLY with a JSON object. No preamble, no markdown fences.
The JSON must have these keys:
  "company_snapshot": string (2-3 sentences: what they do, stage, scale)
  "execution_gap_diagnosis": string (2-4 sentences: inferred biggest execution problem based on their stage and signals)
  "relevant_zeutara_insight": string (2-3 sentences: one specific Zeutara insight directly relevant to their gap)
  "diagnostic_questions": array of exactly 3 strings (the questions Zeutara will explore on the call)
  "confidence_note": string (1 sentence: honest note on data confidence — what is inferred vs known)
"""


def build_user_prompt(form_data: dict) -> str:
    return f"""Generate a Company Intelligence Brief for the following prospect.

COMPANY: {form_data['company_name']}
INDUSTRY: {form_data.get('industry', 'Not specified')}
STAGE: {form_data.get('stage', 'Not specified')}
HEADCOUNT: {form_data.get('headcount', 'Not specified')}
RECENT SIGNAL: {form_data.get('signal', 'Not specified')}
ADDITIONAL CONTEXT: {form_data.get('context', 'None provided')}
CALL DATE: {form_data.get('call_date', 'Not specified')}

Infer the execution gap from the stage and signal. Be specific — "they need better marketing" is not a diagnosis.
If they are hiring their first salesperson, diagnose the motion-building problem.
If they just raised, diagnose the deploy-the-capital-fast problem.
Be direct."""


def generate_brief(form_data: dict) -> dict:
    """Call Claude, parse JSON, and return structured brief data."""

    raw = call_claude(
        SYSTEM_PROMPT,
        build_user_prompt(form_data),
        max_tokens=1500,
    )

    # Remove accidental markdown fences if Claude returns them
    cleaned = re.sub(r"```(?:json)?", "", raw).strip().rstrip("`").strip()

    content = json.loads(cleaned)

    brief_id = str(uuid.uuid4())[:8]

    brief = {
        "id": brief_id,
        "generated_at": datetime.now().strftime("%B %d, %Y at %H:%M"),
        "company_name": form_data["company_name"],
        "industry": form_data.get("industry", ""),
        "stage": form_data.get("stage", ""),
        "headcount": form_data.get("headcount", ""),
        "signal": form_data.get("signal", ""),
        "call_date": form_data.get("call_date", ""),
        "analyst_notes": "",
        **content,
    }

    briefs[brief_id] = brief
    return brief


# --------------------------------------------------------------------------- #
# Routes
# --------------------------------------------------------------------------- #
@app.route("/")
def index():
    return render_template("index.html")


@app.route("/generate", methods=["POST"])
def generate():
    form_data = {
        "company_name": request.form.get("company_name", "").strip(),
        "industry": request.form.get("industry", "").strip(),
        "stage": request.form.get("stage", "").strip(),
        "headcount": request.form.get("headcount", "").strip(),
        "signal": request.form.get("signal", "").strip(),
        "context": request.form.get("context", "").strip(),
        "call_date": request.form.get("call_date", "").strip(),
    }

    if not form_data["company_name"]:
        return jsonify({"error": "Company name is required."}), 400

    try:
        brief = generate_brief(form_data)
        return redirect(url_for("view_brief", brief_id=brief["id"]))

    except ValueError as e:
        return render_template("error.html", message=str(e)), 500

    except json.JSONDecodeError:
        return render_template(
            "error.html",
            message="Claude returned malformed JSON. Try again.",
        ), 500

    except Exception as e:
        return render_template(
            "error.html",
            message=f"API error: {str(e)}",
        ), 500


@app.route("/brief/<brief_id>")
def view_brief(brief_id):
    brief = briefs.get(brief_id)

    if not brief:
        return render_template(
            "error.html",
            message="Brief not found. It may have expired.",
        ), 404

    return render_template("brief.html", brief=brief)


@app.route("/save-notes", methods=["POST"])
def save_notes():
    """AJAX endpoint that saves analyst notes to the in-memory brief."""

    data = request.get_json()

    brief_id = data.get("brief_id", "")
    notes = data.get("notes", "")

    if brief_id not in briefs:
        return jsonify({"ok": False, "error": "Brief not found"}), 404

    briefs[brief_id]["analyst_notes"] = notes

    return jsonify(
        {
            "ok": True,
            "saved_at": datetime.now().strftime("%H:%M:%S"),
        }
    )


@app.route("/all")
def all_briefs():
    """Simple dashboard listing all generated briefs."""

    return render_template("all_briefs.html", briefs=list(briefs.values()))


if __name__ == "__main__":
    print("\n  Zeutara Intelligence Brief Generator")
    print("  ─────────────────────────────────────")
    print("  Running at: http://localhost:5000\n")

    app.run(debug=True, port=5000)