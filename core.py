"""
nanoclaw / core.py
==================
Shared utilities for all nanoclaw AI agents.

Provides:
  - Groq client initialisation
  - Environment config loader
  - AI JSON response parser
  - Gmail IMAP email fetcher
  - Gmail SMTP email sender
  - Common Streamlit UI components

Usage in any nanoclaw app:
    from core import get_groq, load_config, parse_json, fetch_emails

Built by: YounHee Choi
"""

import os
import json
import imaplib
import smtplib
import email
import streamlit as st
from email.header import decode_header
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from groq import Groq
from dotenv import load_dotenv

load_dotenv()


# ── Config ────────────────────────────────────────────────────────────────────

def load_config() -> dict:
    """Load environment variables and return as config dict."""
    return {
        "groq_api_key":       os.getenv("GROQ_API_KEY", ""),
        "gmail_address":      os.getenv("GMAIL_ADDRESS", ""),
        "gmail_app_password": os.getenv("GMAIL_APP_PASSWORD", ""),
    }


def check_config(cfg: dict, keys: list) -> bool:
    """Return True if all required config keys are present and non-empty."""
    return all(cfg.get(k) for k in keys)


# ── Groq client ───────────────────────────────────────────────────────────────

@st.cache_resource
def get_groq(api_key: str = None) -> Groq:
    """Return a cached Groq client. Uses GROQ_API_KEY from env if not provided."""
    key = api_key or os.getenv("GROQ_API_KEY", "")
    if not key:
        raise ValueError("GROQ_API_KEY is not set in .env")
    return Groq(api_key=key)


DEFAULT_MODEL = "llama-3.3-70b-versatile"


def ask_groq(client: Groq, prompt: str, temperature: float = 0.1, model: str = DEFAULT_MODEL) -> str:
    """Send a single prompt to Groq and return the response text."""
    resp = client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": prompt}],
        temperature=temperature
    )
    return resp.choices[0].message.content.strip()


# ── JSON response parser ──────────────────────────────────────────────────────

def parse_json(text: str, fallback: dict = None) -> dict:
    """
    Safely extract and parse the first JSON object found in an LLM response.
    Returns fallback dict if parsing fails.
    """
    try:
        s = text.find("{")
        e = text.rfind("}") + 1
        if s >= 0 and e > s:
            return json.loads(text[s:e])
    except Exception:
        pass
    return fallback or {}


# ── Gmail: fetch emails ───────────────────────────────────────────────────────

def fetch_emails(
    gmail_address: str,
    app_password: str,
    n: int = 10,
    unread_only: bool = False,
    keyword: str = ""
) -> list:
    """
    Fetch recent emails from Gmail inbox via IMAP.

    Args:
        gmail_address:  Gmail address
        app_password:   Gmail app password (16-char)
        n:              Number of emails to fetch (most recent)
        unread_only:    If True, fetch only unread messages
        keyword:        Optional keyword to filter by subject/body/sender

    Returns:
        List of dicts: {subject, from, date, body}
    """
    mail = imaplib.IMAP4_SSL("imap.gmail.com")
    mail.login(gmail_address, app_password)
    mail.select("inbox")

    criteria = "UNSEEN" if unread_only else "ALL"
    _, messages = mail.search(None, criteria)
    ids = messages[0].split()

    if not ids:
        mail.close()
        mail.logout()
        return []

    latest = ids[-n:]
    result = []

    for eid in reversed(latest):
        _, data = mail.fetch(eid, "(RFC822)")
        msg = email.message_from_bytes(data[0][1])

        raw_subject = msg.get("Subject", "(No Subject)")
        parts = decode_header(raw_subject)
        subject = "".join(
            p.decode(enc or "utf-8", errors="ignore") if isinstance(p, bytes) else str(p)
            for p, enc in parts
        )

        sender = msg.get("From", "")
        date   = msg.get("Date", "")
        body   = ""

        if msg.is_multipart():
            for part in msg.walk():
                if part.get_content_type() == "text/plain":
                    body = part.get_payload(decode=True).decode("utf-8", errors="ignore")
                    break
        else:
            raw_body = msg.get_payload(decode=True)
            if raw_body:
                body = raw_body.decode("utf-8", errors="ignore")

        if keyword:
            kw = keyword.lower()
            if kw not in subject.lower() and kw not in body.lower() and kw not in sender.lower():
                continue

        result.append({
            "subject": subject,
            "from":    sender,
            "date":    date,
            "body":    body[:1000]
        })

    mail.close()
    mail.logout()
    return result


# ── Gmail: send email ─────────────────────────────────────────────────────────

def send_email(
    gmail_address: str,
    app_password: str,
    to_address: str,
    subject: str,
    body: str
) -> None:
    """Send an email via Gmail SMTP."""
    msg = MIMEMultipart()
    msg["From"]    = gmail_address
    msg["To"]      = to_address
    msg["Subject"] = subject
    msg.attach(MIMEText(body, "plain"))

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(gmail_address, app_password)
        server.sendmail(gmail_address, to_address, msg.as_string())


# ── UI components ─────────────────────────────────────────────────────────────

def stat_card(value: str, label: str, color: str = "#4285f4") -> str:
    """Return HTML for a stat card."""
    return (
        f'<div class="stat-card">'
        f'<div class="stat-num" style="color:{color}">{value}</div>'
        f'<div class="stat-label">{label}</div>'
        f'</div>'
    )


NANOCLAW_FOOTER = "🤖 Powered by nanoclaw · Built by YounHee Choi"


def render_footer():
    """Render standard nanoclaw footer."""
    st.divider()
    st.caption(NANOCLAW_FOOTER)
