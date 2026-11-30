"""Minimal Gmail read-only OAuth + message sync over REST (no heavy google-api-python-client)."""
from __future__ import annotations

import base64
import os
from typing import Any
from urllib.parse import urlencode

import httpx

GOOGLE_AUTH_URL = "https://accounts.google.com/o/oauth2/v2/auth"
GOOGLE_TOKEN_URL = "https://oauth2.googleapis.com/token"
GMAIL_API = "https://gmail.googleapis.com/gmail/v1/users/me"
SCOPES = "https://www.googleapis.com/auth/gmail.readonly openid email"


def is_gmail_configured() -> bool:
    return bool(os.getenv("GOOGLE_CLIENT_ID") and os.getenv("GOOGLE_CLIENT_SECRET"))


def build_auth_url(state: str = "scopeguard") -> str:
    params = {
        "client_id": os.getenv("GOOGLE_CLIENT_ID", ""),
        "redirect_uri": os.getenv("GOOGLE_REDIRECT_URI", "http://localhost:8000/auth/google/callback"),
        "response_type": "code",
        "scope": SCOPES,
        "access_type": "offline",
        "prompt": "consent",
        "state": state,
    }
    return f"{GOOGLE_AUTH_URL}?{urlencode(params)}"


def exchange_code_for_tokens(code: str) -> dict[str, Any]:
    resp = httpx.post(
        GOOGLE_TOKEN_URL,
        data={
            "code": code,
            "client_id": os.getenv("GOOGLE_CLIENT_ID", ""),
            "client_secret": os.getenv("GOOGLE_CLIENT_SECRET", ""),
            "redirect_uri": os.getenv("GOOGLE_REDIRECT_URI", "http://localhost:8000/auth/google/callback"),
            "grant_type": "authorization_code",
        },
        timeout=15.0,
    )
    resp.raise_for_status()
    return resp.json()


def refresh_access_token(refresh_token: str) -> str:
    resp = httpx.post(
        GOOGLE_TOKEN_URL,
        data={
            "refresh_token": refresh_token,
            "client_id": os.getenv("GOOGLE_CLIENT_ID", ""),
            "client_secret": os.getenv("GOOGLE_CLIENT_SECRET", ""),
            "grant_type": "refresh_token",
        },
        timeout=15.0,
    )
    resp.raise_for_status()
    return resp.json()["access_token"]


def _decode_body(payload: dict[str, Any]) -> str:
    body_data = payload.get("body", {}).get("data")
    if body_data:
        return base64.urlsafe_b64decode(body_data + "==").decode("utf-8", errors="replace").strip()
    for part in payload.get("parts", []):
        if part.get("mimeType") == "text/plain":
            text = _decode_body(part)
            if text:
                return text
    for part in payload.get("parts", []):
        text = _decode_body(part)
        if text:
            return text
    return ""


def fetch_client_messages(refresh_token: str, client_email: str, max_results: int = 10) -> list[dict[str, str]]:
    """Fetch recent plain-text emails from client_email via Gmail REST API."""
    access_token = refresh_access_token(refresh_token)
    headers = {"Authorization": f"Bearer {access_token}"}

    with httpx.Client(headers=headers, timeout=15.0) as client:
        list_resp = client.get(
            f"{GMAIL_API}/messages",
            params={"q": f"from:{client_email}", "maxResults": max_results},
        )
        list_resp.raise_for_status()
        msg_refs = list_resp.json().get("messages", [])

        messages: list[dict[str, str]] = []
        for ref in msg_refs:
            detail = client.get(f"{GMAIL_API}/messages/{ref['id']}", params={"format": "full"})
            detail.raise_for_status()
            data = detail.json()
            hdrs = {h["name"].lower(): h["value"] for h in data.get("payload", {}).get("headers", [])}
            body = _decode_body(data.get("payload", {})) or data.get("snippet", "")
            if body.strip():
                messages.append(
                    {
                        "external_id": ref["id"],
                        "sender": hdrs.get("from", client_email),
                        "body": body.strip(),
                    }
                )
        return messages
