"""
o365_fetch.py - fetch recent Office 365 emails as plain dicts (read only).

    from o365_fetch import fetch_recent_emails, format_email_for_editor

    for msg in fetch_recent_emails(days=1, max_items=25):
        text = format_email_for_editor(msg)

Each email is a dict with these keys:
    id, subject, sender ("Name <address>"), sender_name, sender_address, to, cc,
    received ("2026-12-03 14:32", local time), received_at (ISO 8601 with offset),
    body (plain text), is_read, has_attachments, conversation_id, web_link

This goes through Microsoft Graph, not Outlook COM, so it is safe to call from a QThread
with no pythoncom.CoInitialize(). Calls are serialised with a lock, so threads can share it.

.env: O365_CLIENT_ID, O365_CLIENT_SECRET (required); O365_TOKEN_PATH (default mailbox_tokens,
next to this file, else in the folder above); O365_TOKEN_FILE or EMAIL_TOKEN_FILE names the
token file and is required (there is no built-in default mailbox).
The token needs Mail.Read and must already exist. This folder has no interactive auth
helper; create the token with the O365 device-code flow from your ops runbook and point
`EMAIL_TOKEN_FILE` (or `O365_TOKEN_FILE`) at it.

Another account: create its token once, signing in as that account, save the token file
under `mailbox_tokens/`, then pass token_file="token.json" per call, or set
`O365_TOKEN_FILE` to use it by default.
"""
from __future__ import annotations

import logging
import os
import re
import threading
from datetime import datetime, timedelta, timezone
from pathlib import Path

import O365

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

log = logging.getLogger(__name__)

GRAPH = "https://graph.microsoft.com/v1.0"
WELL_KNOWN_FOLDERS = {"inbox", "drafts", "sentitems", "deleteditems", "junkemail", "archive"}
_FIELDS = "id,subject,from,toRecipients,ccRecipients,receivedDateTime,isRead,hasAttachments,conversationId,webLink"
_PREFER_TEXT = 'outlook.body-content-type="text"'  # Graph converts HTML bodies to plain text
_PAGE_SIZE = 50

_lock = threading.Lock()
_accounts: dict = {}  # one signed-in account per token file


class EmailFetchError(Exception):
    """Configuration, authentication or Graph API failure."""


# --------------------------------------------------------------------------- public API

def fetch_recent_emails(days: float = 1, max_items: int = 25, *, folder: str = "inbox",
                        unread_only: bool = False, sender: str | None = None,
                        new_content_only: bool = False, max_body_chars: int | None = None,
                        mailbox: str | None = None, token_file: str | None = None) -> list[dict]:
    """Emails received in the last `days`, newest first, at most `max_items`. Raises EmailFetchError.

    folder:           'inbox' (default), 'sentitems', 'archive', ... or a path like 'Inbox/Processed'.
    unread_only:      skip messages that have been read.
    sender:           only mail from this exact address.
    new_content_only: body holds just this message's new text, without the quoted thread below it.
    max_body_chars:   cut longer bodies to this length.
    mailbox:          read this shared mailbox instead of the token owner's (needs Mail.Read.Shared).
    token_file:       read as the account in this token file instead of O365_TOKEN_FILE. A file
                      name in the token folder, or a full path.
    """
    if max_items <= 0:
        return []

    cutoff = (datetime.now(timezone.utc) - timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%SZ")
    filters = [f"receivedDateTime ge {cutoff}"]  # must lead, because it is also the sort field
    if unread_only:
        filters.append("isRead eq false")
    if sender:
        filters.append(f"from/emailAddress/address eq {_quote(sender)}")
    body_field = "uniqueBody" if new_content_only else "body"
    params = {"$filter": " and ".join(filters), "$orderby": "receivedDateTime desc",
              "$select": f"{_FIELDS},{body_field}", "$top": min(max_items, _PAGE_SIZE)}

    with _lock:
        try:
            con = _get_account(token_file).con
            base = f"{GRAPH}/users/{mailbox}" if mailbox else f"{GRAPH}/me"
            url = f"{base}/mailFolders/{_folder_id(con, base, folder)}/messages"
            results: list[dict] = []
            while url and len(results) < max_items:
                data = con.get(url, params=params, headers={"Prefer": _PREFER_TEXT}).json()
                results.extend(_to_dict(m, body_field, max_body_chars) for m in data.get("value", []))
                url, params = data.get("@odata.nextLink"), None  # the next link carries the query
        except EmailFetchError:
            raise
        except Exception as exc:
            status = getattr(getattr(exc, "response", None), "status_code", None)
            hint = " (the token may lack Mail.Read; recreate the token with Mail.Read)" if status == 403 else ""
            raise EmailFetchError(f"Couldn't fetch emails from {folder!r}: {exc}{hint}") from exc

    log.info("Fetched %d email(s) from %s", min(len(results), max_items), folder)
    return results[:max_items]


def format_email_for_editor(msg: dict) -> str:
    subject = str(msg.get("subject") or "(No Subject)").strip()
    headers = [f"Subject: {subject}"]
    for label, key in (("From", "sender"), ("To", "to"), ("Cc", "cc"), ("Date", "received")):
        value = str(msg.get(key) or "").strip()
        if value:
            headers.append(f"{label}: {value}")
    body = str(msg.get("body") or "").strip()
    return "\n".join(headers) + f"\n\n{body}"


# --------------------------------------------------------------------------- internals

def _token_name(token_file: str | None) -> str:
    """Explicit argument, else O365_TOKEN_FILE, else EMAIL_TOKEN_FILE. Never an empty name."""
    name = (token_file or os.getenv("O365_TOKEN_FILE") or os.getenv("EMAIL_TOKEN_FILE") or "").strip()
    if not name:
        raise EmailFetchError(
            "No O365 token file configured. Pass token_file=..., or set O365_TOKEN_FILE "
            "(or EMAIL_TOKEN_FILE) to a token file name such as token.json"
        )
    return name


def _token_location(token_file: str | None) -> Path:
    path = Path(_token_name(token_file))
    if path.is_absolute():
        location = path
    else:
        token_dir = Path(os.getenv("O365_TOKEN_PATH", "mailbox_tokens"))
        if not token_dir.is_absolute():  # next to this file if it's there, else the folder above
            here = Path(__file__).resolve().parent
            token_dir = here / token_dir if (here / token_dir).is_dir() else here.parent / token_dir
        location = token_dir / path
    if location.is_dir():
        raise EmailFetchError(f"O365 token path {location} is a directory, not a token file")
    return location


def _get_account(token_file: str | None = None):
    location = _token_location(token_file)
    if location not in _accounts:
        client_id, secret = os.getenv("O365_CLIENT_ID"), os.getenv("O365_CLIENT_SECRET")
        if not client_id or not secret:
            raise EmailFetchError("O365_CLIENT_ID / O365_CLIENT_SECRET not set")
        backend = O365.FileSystemTokenBackend(token_path=str(location.parent), token_filename=location.name)
        account = O365.Account((client_id, secret), token_backend=backend)
        if not account.is_authenticated:
            raise EmailFetchError(f"O365 token {location} is missing or expired")
        _accounts[location] = account
    return _accounts[location]


def _quote(value: str) -> str:
    return "'" + str(value).replace("'", "''") + "'"


def _folder_id(con, base: str, folder: str) -> str:
    """'inbox', 'Sent Items' or 'Inbox/Processed' -> a folder id Graph accepts."""
    parts = [p.strip() for p in folder.strip("/").split("/") if p.strip()]
    if not parts:
        raise EmailFetchError("No folder given")
    folder_id, parent = None, f"{base}/mailFolders"
    if parts[0].replace(" ", "").lower() in WELL_KNOWN_FOLDERS:
        folder_id = parts.pop(0).replace(" ", "").lower()
        parent = f"{base}/mailFolders/{folder_id}/childFolders"
    for part in parts:
        found = con.get(parent, params={"$filter": f"displayName eq {_quote(part)}", "$select": "id"}).json()
        if not found.get("value"):
            raise EmailFetchError(f"Mail folder not found: {folder!r}")
        folder_id = found["value"][0]["id"]
        parent = f"{base}/mailFolders/{folder_id}/childFolders"
    return folder_id


def _person(recipient: dict | None) -> tuple[str, str]:
    address = (recipient or {}).get("emailAddress") or {}
    return address.get("name") or "", address.get("address") or ""


def _display(name: str, address: str) -> str:
    if name and address and name.lower() != address.lower():
        return f"{name} <{address}>"
    return address or name


def _clean(text: str | None) -> str:
    text = (text or "").replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"[ \t\xa0]+\n", "\n", text)  # trailing spaces
    return re.sub(r"\n{3,}", "\n\n", text).strip()  # runs of blank lines


def _to_dict(m: dict, body_field: str, max_body_chars: int | None) -> dict:
    name, address = _person(m.get("from"))
    raw = m.get("receivedDateTime")
    received = datetime.fromisoformat(raw.replace("Z", "+00:00")).astimezone() if raw else None
    body = _clean((m.get(body_field) or {}).get("content"))
    if max_body_chars and len(body) > max_body_chars:
        body = body[:max_body_chars].rstrip() + "\n\n[... truncated]"
    return {
        "id": m.get("id"),
        "subject": m.get("subject") or "",
        "sender": _display(name, address),
        "sender_name": name,
        "sender_address": address,
        "to": ", ".join(_display(*_person(r)) for r in m.get("toRecipients") or []),
        "cc": ", ".join(_display(*_person(r)) for r in m.get("ccRecipients") or []),
        "received": received.strftime("%Y-%m-%d %H:%M") if received else "",
        "received_at": received.isoformat() if received else "",
        "body": body,
        "is_read": bool(m.get("isRead")),
        "has_attachments": bool(m.get("hasAttachments")),
        "conversation_id": m.get("conversationId"),
        "web_link": m.get("webLink"),
    }
