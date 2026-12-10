"""Build a structured PDF log health report, optionally polished by Gemini."""

from __future__ import annotations

import json
import logging
import os
from datetime import datetime
from pathlib import Path
from typing import Any
from xml.sax.saxutils import escape

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------- colours
STATUS_COLORS = {
    "HEALTHY":  "#14532d",
    "WARNING":  "#a16207",
    "CRITICAL": "#7f1d1d",
    "UNKNOWN":  "#4b5563",
}

STATUS_BG = {
    "HEALTHY":  "#dcfce7",
    "WARNING":  "#fef3c7",
    "CRITICAL": "#fee2e2",
    "UNKNOWN":  "#e5e7eb",
}

_ALIASES = {
    "HEALTHY":  {"HEALTHY", "OK", "GOOD", "PASS", "PASSED", "NORMAL"},
    "WARNING":  {"WARNING", "WARN", "DEGRADED", "CONCERN", "ISSUE", "ISSUES"},
    "CRITICAL": {"CRITICAL", "ERROR", "FAILED", "FAILURE", "DOWN", "FATAL"},
}

# Values the health agent returns when there is nothing to do; they are not recommendations.
_NO_ACTION_VALUES = {
    "none", "none required", "no action required", "no action needed",
    "nothing required", "n/a", "na",
}


# ---------------------------------------------------------------- helpers
def _esc(text: Any) -> str:
    return escape(str(text)) if text is not None else ""


def _normalise_status(value: Any) -> str:
    if not value:
        return "UNKNOWN"
    v = str(value).strip().upper()
    for canonical, aliases in _ALIASES.items():
        if v in aliases:
            return canonical
    return "UNKNOWN"


def _pick(d: dict, *keys, default=None):
    for k in keys:
        if k in d and d[k] not in (None, "", [], {}):
            return d[k]
    return default


def _as_list(value: Any) -> list[str]:
    if value is None:
        return []
    if isinstance(value, str):
        return [line.strip() for line in value.splitlines() if line.strip()]
    if isinstance(value, (list, tuple)):
        out: list[str] = []
        for item in value:
            if isinstance(item, str):
                if item.strip():
                    out.append(item.strip())
            elif isinstance(item, dict):
                label = _pick(item, "issue", "finding", "action", "recommendation",
                              "description", "text", "summary", default=None)
                if label:
                    out.append(str(label))
                else:
                    out.append(json.dumps(item, ensure_ascii=False))
            else:
                out.append(str(item))
        return out
    if isinstance(value, dict):
        return [f"{k}: {v}" for k, v in value.items()]
    return [str(value)]


def _drop_no_action(items: list[str]) -> list[str]:
    """Remove 'None required' / 'N/A' style placeholders from recommendations."""
    kept: list[str] = []
    for item in items:
        key = str(item).strip().rstrip(".").lower()
        if key not in _NO_ACTION_VALUES:
            kept.append(item)
    return kept


# ---------------------------------------------------------------- normalise
def normalize_health_report(
    raw_report: Any,
    projects_meta: dict | None = None,
    scan_status: dict | None = None,
) -> dict[str, dict]:
    """Collapse any reasonable LLM return shape into:
        {project_name: {status, summary, issues, recommendations, raw}}
    """
    projects_meta = projects_meta or {}
    scan_status = scan_status or {}

    # Some implementations nest under "projects" or "report".
    if isinstance(raw_report, dict):
        for wrap in ("projects", "report", "health_report", "results"):
            if isinstance(raw_report.get(wrap), dict):
                raw_report = raw_report[wrap]
                break

    if not isinstance(raw_report, dict):
        return {}

    normalised: dict[str, dict] = {}

    for name, payload in raw_report.items():
        if isinstance(payload, dict):
            status = _normalise_status(
                _pick(payload, "status", "health", "overall_status", "severity",
                      "risk_level", default="UNKNOWN")
            )
            summary = _pick(payload, "summary", "overview", "assessment",
                            "description", default="")
            issues = _as_list(_pick(payload, "issues", "concerns", "findings",
                                    "problems", "alerts", "key_signals", default=[]))
            recommendations = _drop_no_action(_as_list(_pick(
                payload, "recommendations", "actions", "next_steps",
                "suggested_actions", "recommended_action", default=[])))
        else:
            status = _normalise_status(payload)
            summary = str(payload) if payload else ""
            issues = []
            recommendations = []
            payload = {"raw": payload}

        if scan_status.get(name) is False:
            # Scan incomplete: never claim Healthy.
            if status == "HEALTHY":
                status = "UNKNOWN"
            issues = issues + [
                "Scan was incomplete (scan_limit_reached or unreadable_files). "
                "Treat the healthy status as provisional."
            ]

        normalised[name] = {
            "status": status,
            "summary": summary,
            "issues": issues,
            "recommendations": recommendations,
            "raw": payload,
            "meta": projects_meta.get(name, {}) or {},
            "scan_complete": scan_status.get(name, True),
        }

    return normalised


def overall_status(normalised: dict[str, dict]) -> str:
    statuses = [p["status"] for p in normalised.values()]
    if "CRITICAL" in statuses:
        return "CRITICAL"
    if "WARNING" in statuses:
        return "WARNING"
    if statuses and all(s == "HEALTHY" for s in statuses):
        return "HEALTHY"
    return "UNKNOWN"


def status_count(normalised: dict[str, dict], target: str) -> int:
    return sum(1 for p in normalised.values() if p["status"] == target)


# ---------------------------------------------------------------- auto summary
def build_deterministic_summary(normalised: dict[str, dict], period_hours: int) -> str:
    total = len(normalised)
    if total == 0:
        return f"No projects were checked in the last {period_hours} hours."

    healthy = status_count(normalised, "HEALTHY")
    warning = status_count(normalised, "WARNING")
    critical = status_count(normalised, "CRITICAL")
    unknown = status_count(normalised, "UNKNOWN")

    lines = [
        f"Across {total} registered project(s) checked over the last "
        f"{period_hours} hours: {healthy} healthy, {warning} warning, "
        f"{critical} critical, {unknown} unknown."
    ]

    if critical:
        names = [n for n, p in normalised.items() if p["status"] == "CRITICAL"]
        lines.append("Critical: " + ", ".join(names) + ".")

    if warning:
        names = [n for n, p in normalised.items() if p["status"] == "WARNING"]
        lines.append("Warning: " + ", ".join(names) + ".")

    actions: list[str] = []
    seen: set[str] = set()
    for p in normalised.values():
        if p["status"] not in ("CRITICAL", "WARNING"):
            continue
        for rec in p["recommendations"]:
            if rec not in seen:
                seen.add(rec)
                actions.append(rec)
            if len(actions) >= 3:
                break
        if len(actions) >= 3:
            break

    if actions:
        lines.append("Top actions: " + "; ".join(actions) + ".")
    elif critical or warning:
        lines.append("No explicit actions were returned by the health agent; "
                     "review the per-project sections for detail.")
    else:
        lines.append("No action is required.")

    return " ".join(lines)


# ---------------------------------------------------------------- gemini
def gemini_polish_summary(
    normalised: dict[str, dict],
    period_hours: int,
    *,
    model: str = "gemini-3.8-flash",
) -> str:
    """Ask Gemini to rephrase the deterministic data as a short exec summary.
    Raises on any failure; caller should fall back to the deterministic text.
    """
    from google import genai  # type: ignore
    from google.genai.types import GenerateContentConfig  # type: ignore

    payload = {
        name: {
            "status": p["status"],
            "summary": p["summary"],
            "issues": p["issues"],
            "recommendations": p["recommendations"],
            "scan_complete": p["scan_complete"],
        }
        for name, p in normalised.items()
    }

    prompt = (
        "You are writing the executive summary of an operational log-health "
        "report for an operations manager.\n\n"
        "RULES:\n"
        "- Stay strictly factual. Do NOT invent issues, projects, or numbers.\n"
        "- 2 to 3 short paragraphs, plain text, no markdown, no bullet lists.\n"
        "- Mention overall posture, which projects need attention, and the "
        "top 1-3 recommended actions.\n"
        "- If a project's scan_complete is false, say its status is provisional.\n\n"
        f"PERIOD: last {period_hours} hours\n"
        f"DATA:\n{json.dumps(payload, indent=2, ensure_ascii=False)}\n\n"
        "Return only the summary text."
    )

    client = genai.Client()
    response = client.models.generate_content(
        model=model,
        contents=prompt,
        config=GenerateContentConfig(temperature=0.2),
    )
    text = (getattr(response, "text", "") or "").strip()
    if not text:
        raise RuntimeError("Gemini returned an empty summary")
    return text


# ---------------------------------------------------------------- PDF
def build_pdf_report(
    normalised: dict[str, dict],
    output_path: Path,
    *,
    title: str = "Log Health Report",
    period_hours: int = 24,
    interval_hours: int | None = None,
    executive_summary: str | None = None,
    generated_at: datetime | None = None,
    agent_identity: str = "",
) -> Path:
    """Render the normalised report to a PDF. Returns the written path."""
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
    from reportlab.lib.units import mm
    from reportlab.platypus import (
        HRFlowable,
        KeepTogether,
        PageBreak,
        Paragraph,
        SimpleDocTemplate,
        Spacer,
        Table,
        TableStyle,
    )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    generated_at = generated_at or datetime.now()
    summary = executive_summary or build_deterministic_summary(normalised, period_hours)
    overall = overall_status(normalised)

    styles = getSampleStyleSheet()
    H1 = ParagraphStyle("H1", parent=styles["Heading1"], fontSize=20,
                        leading=24, spaceAfter=4, textColor=colors.HexColor("#0f172a"))
    H2 = ParagraphStyle("H2", parent=styles["Heading2"], fontSize=13,
                        leading=16, spaceBefore=10, spaceAfter=6,
                        textColor=colors.HexColor("#0f172a"))
    H3 = ParagraphStyle("H3", parent=styles["Heading3"], fontSize=11,
                        leading=14, spaceBefore=8, spaceAfter=4,
                        textColor=colors.HexColor("#1e293b"))
    BODY = ParagraphStyle("BODY", parent=styles["BodyText"], fontSize=9.5,
                          leading=13, spaceAfter=4, textColor=colors.HexColor("#111827"))
    META = ParagraphStyle("META", parent=styles["BodyText"], fontSize=8.5,
                          leading=11, textColor=colors.HexColor("#475569"))
    BADGE = ParagraphStyle("BADGE", parent=styles["BodyText"], fontSize=9,
                           leading=11, alignment=1,
                           textColor=colors.white, fontName="Helvetica-Bold")

    def _badge(status: str) -> Table:
        colour = STATUS_COLORS.get(status, STATUS_COLORS["UNKNOWN"])
        t = Table([[Paragraph(status, BADGE)]], colWidths=[34 * mm], rowHeights=[7 * mm])
        t.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor(colour)),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
            ("LEFTPADDING", (0, 0), (-1, -1), 4),
            ("RIGHTPADDING", (0, 0), (-1, -1), 4),
            ("TOPPADDING", (0, 0), (-1, -1), 2),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
        ]))
        return t

    def _kv_table(rows: list[tuple[str, str]]) -> Table:
        data = [[Paragraph(f"<b>{_esc(k)}</b>", META), Paragraph(_esc(v), META)]
                for k, v in rows]
        t = Table(data, colWidths=[38 * mm, None])
        t.setStyle(TableStyle([
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
            ("TOPPADDING", (0, 0), (-1, -1), 2),
            ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ]))
        return t

    def _footer(canvas, doc):
        canvas.saveState()
        canvas.setFont("Helvetica", 7.5)
        canvas.setFillColor(colors.HexColor("#64748b"))
        canvas.drawString(15 * mm, 12 * mm, f"{title} — {generated_at:%Y-%m-%d %H:%M}")
        canvas.drawRightString(A4[0] - 15 * mm, 12 * mm, f"Page {canvas.getPageNumber()}")
        canvas.setStrokeColor(colors.HexColor("#cbd5e1"))
        canvas.line(15 * mm, 16 * mm, A4[0] - 15 * mm, 16 * mm)
        canvas.restoreState()

    doc = SimpleDocTemplate(
        str(output_path),
        pagesize=A4,
        leftMargin=15 * mm, rightMargin=15 * mm,
        topMargin=15 * mm, bottomMargin=20 * mm,
        title=title,
        author=agent_identity or "Maintenance Agent",
    )

    story: list = []

    # --- Header block ------------------------------------------------
    header_row = Table(
        [[Paragraph(f"<b>{_esc(title)}</b>", H1), _badge(overall)]],
        colWidths=[None, 34 * mm],
    )
    header_row.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ALIGN", (1, 0), (1, 0), "RIGHT"),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 0),
    ]))
    story.append(header_row)
    story.append(Spacer(1, 4 * mm))

    meta_rows = [
        ("Generated", generated_at.strftime("%Y-%m-%d %H:%M:%S")),
        ("Period", f"Last {period_hours} hours"),
    ]
    if interval_hours:
        meta_rows.append(("Interval", f"Every {interval_hours} hour(s)"))
    meta_rows.append(("Projects checked", str(len(normalised))))
    if agent_identity:
        meta_rows.append(("Agent", agent_identity))
    story.append(_kv_table(meta_rows))
    story.append(Spacer(1, 4 * mm))
    story.append(HRFlowable(width="100%", thickness=0.6,
                            color=colors.HexColor("#cbd5e1")))
    story.append(Spacer(1, 4 * mm))

    # --- Executive summary ------------------------------------------
    story.append(Paragraph("Executive Summary", H2))
    for para in summary.split("\n\n"):
        if para.strip():
            story.append(Paragraph(_esc(para.strip()), BODY))
    story.append(Spacer(1, 3 * mm))

    # --- Counts table -----------------------------------------------
    counts = [
        ("Healthy",  status_count(normalised, "HEALTHY"),  STATUS_COLORS["HEALTHY"]),
        ("Warning",  status_count(normalised, "WARNING"),  STATUS_COLORS["WARNING"]),
        ("Critical", status_count(normalised, "CRITICAL"), STATUS_COLORS["CRITICAL"]),
        ("Unknown",  status_count(normalised, "UNKNOWN"),  STATUS_COLORS["UNKNOWN"]),
    ]
    count_data = [[
        Paragraph(f'<font color="{c}"><b>{n}</b></font>', BODY),
        Paragraph(f'<font size="7">{label}</font>', META),
    ] for label, n, c in counts]
    count_table = Table(
        [[d[0] for d in count_data], [d[1] for d in count_data]],
        colWidths=[45 * mm] * 4,
        rowHeights=[10 * mm, 6 * mm],
    )
    count_table.setStyle(TableStyle([
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#f8fafc")),
        ("BOX", (0, 0), (-1, -1), 0.5, colors.HexColor("#e2e8f0")),
        ("INNERGRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#e2e8f0")),
    ]))
    story.append(count_table)
    story.append(Spacer(1, 5 * mm))

    # --- Per-project sections ---------------------------------------
    story.append(Paragraph("Project Details", H2))

    for name, p in sorted(normalised.items(),
                          key=lambda kv: (
                              {"CRITICAL": 0, "WARNING": 1, "UNKNOWN": 2, "HEALTHY": 3}
                              .get(kv[1]["status"], 4),
                              kv[0],
                          )):
        block: list = []
        title_row = Table(
            [[Paragraph(f"<b>{_esc(name)}</b>", H3), _badge(p["status"])]],
            colWidths=[None, 34 * mm],
        )
        title_row.setStyle(TableStyle([
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("ALIGN", (1, 0), (1, 0), "RIGHT"),
            ("LEFTPADDING", (0, 0), (-1, -1), 0),
            ("RIGHTPADDING", (0, 0), (-1, -1), 0),
        ]))
        block.append(title_row)
        block.append(Spacer(1, 1 * mm))

        if not p["scan_complete"]:
            block.append(Paragraph(
                '<font color="#a16207"><b>Scan incomplete.</b></font> '
                "Status is provisional.",
                META,
            ))
            block.append(Spacer(1, 1 * mm))

        if p["summary"]:
            block.append(Paragraph(_esc(p["summary"]), BODY))

        if p["issues"]:
            block.append(Paragraph("Key findings", H3))
            for issue in p["issues"]:
                block.append(Paragraph(f"• {_esc(issue)}", BODY))

        if p["recommendations"]:
            block.append(Paragraph("Recommended actions", H3))
            for rec in p["recommendations"]:
                block.append(Paragraph(f"• {_esc(rec)}", BODY))

        if not p["summary"] and not p["issues"] and not p["recommendations"]:
            block.append(Paragraph(
                "No structured assessment was returned. Raw payload included below.",
                META,
            ))
            raw_json = json.dumps(p["raw"], indent=2, ensure_ascii=False)
            for line in raw_json.splitlines():
                block.append(Paragraph(f"<font size='7'>{_esc(line)}</font>", META))

        block.append(Spacer(1, 3 * mm))
        block.append(HRFlowable(width="100%", thickness=0.3,
                                color=colors.HexColor("#e2e8f0")))
        block.append(Spacer(1, 3 * mm))
        story.append(KeepTogether(block))

    # --- Scan limitations --------------------------------------------
    incomplete = [n for n, p in normalised.items() if not p["scan_complete"]]
    if incomplete:
        story.append(PageBreak())
        story.append(Paragraph("Scan Limitations", H2))
        story.append(Paragraph(
            "The following projects could not be fully assessed in this cycle "
            "because the production scan reported scan_limit_reached or "
            "unreadable_files. Their status is provisional.",
            BODY,
        ))
        for name in incomplete:
            story.append(Paragraph(f"• {_esc(name)}", BODY))

    doc.build(story, onFirstPage=_footer, onLaterPages=_footer)
    return output_path