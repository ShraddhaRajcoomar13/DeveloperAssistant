"""
o365_send.py - minimal Office 365 email sender (send only).

    from o365_send import send_email
    send_email("a@example.com; b@example.com", "Load complete", "<p>Done.</p>", attachments=["report.xlsx"])
    send_email("a@example.com", "Hi", "<p>From my account</p>", token_file="token.json")

.env: O365_CLIENT_ID, O365_CLIENT_SECRET (required); O365_TOKEN_PATH (default mailbox_tokens,
next to this file, else in the folder above); O365_TOKEN_FILE or EMAIL_TOKEN_FILE names the
token file and is required (there is no built-in default mailbox).
Uses existing token files; this folder has no auth helper, so create or renew the token
with the O365 device-code flow and point `O365_TOKEN_FILE` / `EMAIL_TOKEN_FILE` at it.
There is no built-in default mailbox.
"""
import logging
import os
import re
from pathlib import Path

import O365

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

log = logging.getLogger(__name__)
_accounts = {}  # one signed-in account per token file


def _token_name(token_file):
    """Explicit argument, else O365_TOKEN_FILE, else EMAIL_TOKEN_FILE. Never an empty name."""
    name = (token_file or os.getenv("O365_TOKEN_FILE") or os.getenv("EMAIL_TOKEN_FILE") or "").strip()
    if not name:
        raise RuntimeError(
            "No O365 token file configured. Pass token_file=..., or set O365_TOKEN_FILE "
            "(or EMAIL_TOKEN_FILE) to a token file name such as token.json"
        )
    return name


def _get_account(token_file=None):
    location = Path(_token_name(token_file))
    if not location.is_absolute():
        token_dir = Path(os.getenv("O365_TOKEN_PATH", "mailbox_tokens"))
        if not token_dir.is_absolute():  # next to this file if it's there, else the folder above
            here = Path(__file__).resolve().parent
            token_dir = here / token_dir if (here / token_dir).is_dir() else here.parent / token_dir
        location = token_dir / location
    if location.is_dir():
        raise RuntimeError(f"O365 token path {location} is a directory, not a token file")
    if location not in _accounts:
        client_id, secret = os.getenv("O365_CLIENT_ID"), os.getenv("O365_CLIENT_SECRET")
        if not client_id or not secret:
            raise RuntimeError("O365_CLIENT_ID / O365_CLIENT_SECRET not set")
        backend = O365.FileSystemTokenBackend(token_path=str(location.parent), token_filename=location.name)
        account = O365.Account((client_id, secret), token_backend=backend)
        if not account.is_authenticated:
            raise RuntimeError(f"O365 token {location} is missing or expired")
        _accounts[location] = account
    return _accounts[location]


def _split(addresses):
    """'a@x.com; b@x.com' or a list -> list of addresses."""
    if isinstance(addresses, str):
        addresses = [addresses]
    return [a.strip() for item in addresses or [] for a in re.split(r"[;,]", item) if a.strip()]


def send_email(to, subject, body, cc=None, bcc=None, attachments=None, html=True, token_file=None):
    """Send an email. Returns True on success, False on failure (logged).

    token_file: send as the account in this token file instead of O365_TOKEN_FILE.
    """
    try:
        missing = [a for a in attachments or [] if not Path(a).is_file()]
        if missing:
            raise FileNotFoundError(f"attachment not found: {', '.join(map(str, missing))}")
        msg = _get_account(token_file).new_message()
        msg.to.add(_split(to))
        msg.cc.add(_split(cc))
        msg.bcc.add(_split(bcc))
        msg.subject = subject
        msg.body_type = "HTML" if html else "Text"
        msg.body = body
        if attachments:
            msg.save_draft()  # draft first, so files over 3 MB can go through an upload session
            msg.attachments.add([Path(a) for a in attachments])
            msg.save_draft()
        if not msg.send():
            raise RuntimeError("Graph API rejected the message")
        log.info("Email sent: '%s'", subject)
        return True
    except Exception as exc:
        log.error("Email '%s' failed: %s", subject, exc)
        return False
