"""Tests for the log-health normaliser and PDF field mapping.

Regression coverage for `key_signals` / `recommended_action` being dropped, which left
every delivered report without its "Key findings" and "Recommended actions" sections.
"""

from log_health_pdf import (
    build_deterministic_summary,
    build_pdf_report,
    normalize_health_report,
)

PROJECT = "STTT ETL"
DEGRADED = {
    "status": "DEGRADED",
    "summary": "Errors rising.",
    "key_signals": ["500s on /orders"],
    "recommended_action": "Restart worker",
}


def _normalise(payload, name=PROJECT):
    raw = {"provider": "openai", "projects": {name: payload}}
    return normalize_health_report(raw, {name: {}}, {name: True})[name]


def test_agent_shape_maps_signals_and_action():
    p = _normalise(DEGRADED)

    assert p["status"] == "WARNING"
    assert p["issues"] == ["500s on /orders"]
    assert p["recommendations"] == ["Restart worker"]


def test_placeholder_action_is_dropped():
    p = _normalise(
        {
            "status": "HEALTHY",
            "summary": "Operating normally.",
            "key_signals": ["daily run completed"],
            "recommended_action": "None required.",
        }
    )

    assert p["issues"] == ["daily run completed"]
    assert p["recommendations"] == []


def test_canonical_fields_still_work():
    p = _normalise(
        {
            "status": "CRITICAL",
            "summary": "Database down.",
            "issues": ["db down"],
            "recommendations": ["Page on-call"],
        }
    )

    assert p["issues"] == ["db down"]
    assert p["recommendations"] == ["Page on-call"]


def test_summary_includes_top_action_for_warning():
    summary = build_deterministic_summary({PROJECT: _normalise(DEGRADED)}, 24)

    assert "Restart worker" in summary
    assert "No explicit actions were returned" not in summary


def test_pdf_builds_with_findings(tmp_path):
    out = build_pdf_report(
        {PROJECT: _normalise(DEGRADED)},
        tmp_path / "report.pdf",
        period_hours=24,
    )

    assert out.exists()
    assert out.stat().st_size > 0
