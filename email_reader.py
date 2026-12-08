"""
email_reader.py - reads and sends from the agent's mailbox with its own O365 token.

Needs o365_fetch.py and o365_send.py in the same folder (or importable) and the usual .env
with O365_CLIENT_ID / O365_CLIENT_SECRET.

Create the mailbox's token once (this folder has no auth helper; use the O365 device-code
flow from your ops runbook), save it under `mailbox_tokens/`, then set `EMAIL_TOKEN_FILE`
in .env to that file name.

    for msg in fetch_recent_emails(days=1):
        text = format_email_for_editor(msg)
        reply_to_email(msg, "Thanks, received.")            # same thread, original quoted below
    send_email("a@example.com", "Daily summary", "All feeds loaded.", attachments=["summary.xlsx"])

Uses Microsoft Graph, not Outlook COM, so it is safe inside a QThread with no
pythoncom.CoInitialize(). fetch_recent_emails raises EmailFetchError on failure;
send_email and reply_to_email return False and log the reason.
"""
import html as _html
import logging
import os
import threading

import o365_send
from o365_fetch import EmailFetchError, fetch_recent_emails as _fetch

__all__ = ["fetch_recent_emails", "format_email_for_editor", "send_email", "reply_to_email", "EmailFetchError"]

log = logging.getLogger(__name__)

# Token file for the mailbox this app reads and sends from: a name in the token folder, or a full path.
TOKEN_FILE = os.getenv("EMAIL_TOKEN_FILE", "token.json")

# One mailbox call at a time, so two threads never refresh and rewrite the token file together.
_lock = threading.Lock()


def fetch_recent_emails(days: int = 1, max_items: int = 25) -> list[dict]:
    """Emails from the last `days`, newest first.

    Each dict has id, subject, sender, to, cc, received, body (plain text) and more; see o365_fetch.
    """
    with _lock:
        return _fetch(days=days, max_items=max_items, token_file=TOKEN_FILE)


def format_email_for_editor(msg: dict) -> str:
    subject = str(msg.get("subject") or "(No Subject)").strip()
    headers = [f"Subject: {subject}"]
    for label, key in (("From", "sender"), ("To", "to"), ("Cc", "cc"), ("Date", "received")):
        value = str(msg.get(key) or "").strip()
        if value:
            headers.append(f"{label}: {value}")
    body = str(msg.get("body") or "").strip()
    return "\n".join(headers) + f"\n\n{body}"


def send_email(to, subject: str, body: str, cc=None, bcc=None, attachments=None, html: bool = False) -> bool:
    """Send a new email from this mailbox. Returns True on success, False on failure (logged).

    to, cc, bcc:  'a@x.com; b@x.com' or a list.
    attachments:  file paths.
    html:         body is HTML. By default it is plain text, as written in the editor.
    """
    with _lock:
        return o365_send.send_email(to, subject, body, cc=cc, bcc=bcc, attachments=attachments,
                                    html=html, token_file=TOKEN_FILE)


def reply_to_email(msg: dict, body: str, *, reply_all: bool = False, html: bool = False) -> bool:
    """Reply to an email from fetch_recent_emails. Returns True on success, False on failure (logged).

    The reply goes in the same conversation, with "RE:" on the subject and the original quoted below.
    reply_all: also reply to everyone the original was sent to.
    html:      body is HTML. By default it is plain text, as written in the editor.
    """
    subject = msg.get("subject") or "(No Subject)"
    try:
        if not msg.get("id"):
            raise ValueError("the message has no id; pass a dict from fetch_recent_emails")
        with _lock:
            original = o365_send._get_account(TOKEN_FILE).mailbox().get_message(object_id=msg["id"])
            if original is None:
                raise LookupError("original message not found (moved or deleted?)")
            draft = original.reply(to_all=reply_all)
            if draft is None:
                raise RuntimeError("Graph refused to create the reply")
            if draft.body_type == "html" and not html:
                body = ('<div style="font-family:Calibri,Arial,sans-serif;font-size:11pt;">'
                        + _html.escape(body).replace("\n", "<br>") + "</div>")
            draft.body = body  # goes above the quoted original
            if not draft.send():
                raise RuntimeError("Graph API rejected the reply")
        log.info("Replied to '%s'", subject)
        return True
    except Exception as exc:
        log.error("Reply to '%s' failed: %s", subject, exc)
        return False