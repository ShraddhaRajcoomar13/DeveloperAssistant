# email_reader.py (example adapter around your existing reader)
from datetime import datetime


def fetch_recent_emails(days: int = 1, max_items: int = 20) -> list[dict]:
    """
    Replace the body below with your existing pywin32 / Outlook / Graph reader.
    Each returned item should provide 'subject', 'sender', 'received', and 'body'.
    """
    # Example return shape:
    # return [
    #     {
    #         "id": "msg-001",
    #         "subject": "Supplier ETL Job Failed",
    #         "sender": "ops@example.com",
    #         "received": "2026-12-03 05:10",
    #         "body": "The supplier ETL job failed overnight...",
    #     }
    # ]
    raise NotImplementedError("Wire fetch_recent_emails() to your email reading module.")


def format_email_for_editor(msg: dict) -> str:
    subject = msg.get("subject", "(No Subject)")
    sender = msg.get("sender", "")
    received = msg.get("received", "")
    body = msg.get("body", "")
    header_lines = [f"Subject: {subject}"]
    if sender:
        header_lines.append(f"From: {sender}")
    if received:
        header_lines.append(f"Date: {received}")
    return "\n".join(header_lines) + f"\n\n{body}".strip()