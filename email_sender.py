"""Send the scheduled log-health report through the agent's Office 365 mailbox.

Transport is owned by `email_reader.send_email` (Microsoft Graph, Mail.Send), so this
module needs no SMTP settings. Failures raise, so a caller can never mistake a failed
delivery for a successful one.
"""

from __future__ import annotations

from pathlib import Path
from typing import Iterable


def send_report_email(
    *,
    to: Iterable[str],
    cc: Iterable[str],
    bcc: Iterable[str],
    subject: str,
    body_text: str,
    pdf_path: Path,
) -> None:
    """Send `body_text` with `pdf_path` attached.

    Raises RuntimeError when the transport reports failure.
    """
    from email_reader import send_email

    sent = send_email(
        to=list(to),
        cc=list(cc),
        bcc=list(bcc),
        subject=subject,
        body=body_text,
        attachments=[str(pdf_path)],
    )
    if not sent:
        raise RuntimeError(
            "email_reader.send_email returned False; see the o365_send log entry"
        )
