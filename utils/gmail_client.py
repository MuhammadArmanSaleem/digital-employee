"""
Shared Gmail API helpers for MCP server and orchestrator (Silver Tier).

Uses the same credential paths as watchers/gmail_watcher.py.
Requires optional deps: uv sync --extra gmail
"""

from __future__ import annotations

import base64
import logging
import os
from email.mime.text import MIMEText
from pathlib import Path
from typing import Any, Dict, List, Optional

from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

# Read + send + drafts (covers list/get for search)
GMAIL_SCOPES = [
    "https://www.googleapis.com/auth/gmail.modify",
]


def project_root() -> Path:
    return Path(__file__).resolve().parent.parent


def credentials_path() -> Path:
    p = os.getenv("GMAIL_CREDENTIALS_PATH")
    if p:
        return Path(p)
    return project_root() / "credentials" / "gmail_credentials.json"


def token_path() -> Path:
    p = os.getenv("GMAIL_TOKEN_PATH")
    if p:
        return Path(p)
    return project_root() / "credentials" / "gmail_token.json"


def is_dry_run() -> bool:
    return os.getenv("DRY_RUN", "false").lower() in ("1", "true", "yes")


def build_service():
    """Return Gmail API service or None if unavailable / not configured."""
    try:
        from google.auth.transport.requests import Request
        from google.oauth2.credentials import Credentials
        from google_auth_oauthlib.flow import InstalledAppFlow
        from googleapiclient.discovery import build
    except ImportError:
        logger.warning("Google API libraries missing. Install: uv sync --extra gmail")
        return None

    creds_file = credentials_path()
    tok_file = token_path()
    if not creds_file.exists():
        logger.warning("Gmail credentials not found: %s", creds_file)
        return None

    creds: Optional[Credentials] = None
    if tok_file.exists():
        creds = Credentials.from_authorized_user_file(str(tok_file), GMAIL_SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(str(creds_file), GMAIL_SCOPES)
            creds = flow.run_local_server(port=0)
        tok_file.parent.mkdir(parents=True, exist_ok=True)
        tok_file.write_text(creds.to_json(), encoding="utf-8")

    return build("gmail", "v1", credentials=creds)


def _encode_raw(msg: MIMEText) -> Dict[str, str]:
    raw = base64.urlsafe_b64encode(msg.as_bytes()).decode("utf-8")
    return {"raw": raw}


def send_message(
    to: str,
    subject: str,
    body: str,
    *,
    dry_run: Optional[bool] = None,
) -> Dict[str, Any]:
    """Send a plain-text email. Respects DRY_RUN."""
    d = is_dry_run() if dry_run is None else dry_run
    if d:
        logger.info("[DRY RUN] send_message to=%s subject=%s", to, subject)
        return {"ok": True, "dry_run": True, "to": to, "subject": subject}

    service = build_service()
    if not service:
        return {"ok": False, "error": "gmail_service_unavailable"}

    msg = MIMEText(body, "plain", "utf-8")
    msg["to"] = to
    msg["subject"] = subject
    sent = (
        service.users()
        .messages()
        .send(userId="me", body=_encode_raw(msg))
        .execute()
    )
    return {"ok": True, "id": sent.get("id"), "threadId": sent.get("threadId")}


def create_draft(
    to: str,
    subject: str,
    body: str,
    *,
    dry_run: Optional[bool] = None,
) -> Dict[str, Any]:
    d = is_dry_run() if dry_run is None else dry_run
    if d:
        logger.info("[DRY RUN] create_draft to=%s subject=%s", to, subject)
        return {"ok": True, "dry_run": True}

    service = build_service()
    if not service:
        return {"ok": False, "error": "gmail_service_unavailable"}

    msg = MIMEText(body, "plain", "utf-8")
    msg["to"] = to
    msg["subject"] = subject
    draft = (
        service.users()
        .drafts()
        .create(userId="me", body={"message": _encode_raw(msg)})
        .execute()
    )
    return {"ok": True, "id": draft.get("id")}


def search_messages(query: str, max_results: int = 10, *, dry_run: Optional[bool] = None) -> Dict[str, Any]:
    d = is_dry_run() if dry_run is None else dry_run
    if d:
        logger.info("[DRY RUN] search_messages query=%s", query)
        return {"ok": True, "dry_run": True, "messages": []}

    service = build_service()
    if not service:
        return {"ok": False, "error": "gmail_service_unavailable", "messages": []}

    res = (
        service.users()
        .messages()
        .list(userId="me", q=query, maxResults=max_results)
        .execute()
    )
    mids = [m["id"] for m in res.get("messages", [])]
    return {"ok": True, "message_ids": mids, "resultSizeEstimate": res.get("resultSizeEstimate")}
