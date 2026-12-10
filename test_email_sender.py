"""Tests for the report email adapter.

Network-free: `email_reader.send_email` is replaced with a stub, so no Graph call is made.
"""

import pytest

import email_reader
import email_sender


def _pdf(tmp_path):
    path = tmp_path / "report.pdf"
    path.write_bytes(b"%PDF-1.4\n")
    return path


def test_send_report_email_forwards_message(monkeypatch, tmp_path):
    calls = []

    def fake_send_email(**kwargs):
        calls.append(kwargs)
        return True

    monkeypatch.setattr(email_reader, "send_email", fake_send_email)
    pdf = _pdf(tmp_path)

    email_sender.send_report_email(
        to=["a@example.com"],
        cc=["b@example.com"],
        bcc=["c@example.com"],
        subject="[Log Health] 2026-12-07",
        body_text="All projects healthy.",
        pdf_path=pdf,
    )

    assert calls == [
        {
            "to": ["a@example.com"],
            "cc": ["b@example.com"],
            "bcc": ["c@example.com"],
            "subject": "[Log Health] 2026-12-07",
            "body": "All projects healthy.",
            "attachments": [str(pdf)],
        }
    ]


def test_send_report_email_raises_when_transport_fails(monkeypatch, tmp_path):
    monkeypatch.setattr(email_reader, "send_email", lambda **kwargs: False)

    with pytest.raises(RuntimeError, match="returned False"):
        email_sender.send_report_email(
            to=["a@example.com"],
            cc=[],
            bcc=[],
            subject="S",
            body_text="B",
            pdf_path=_pdf(tmp_path),
        )
