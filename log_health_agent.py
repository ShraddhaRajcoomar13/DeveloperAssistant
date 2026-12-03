import json
import os
from pathlib import Path
from typing import Any

from google import genai
from google.genai import types
from openai import OpenAI

OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4.1-mini-2025-04-14")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.8-flash")
MAX_LOG_CHARS = 12000

SYSTEM_INSTRUCTIONS = """
You are a Log Health Monitoring Agent.
Given a project's name, metadata, and recent log contents, evaluate its operational health.
Return ONLY valid JSON with this exact schema:
{
  "status": "HEALTHY" | "DEGRADED" | "CRITICAL" | "UNKNOWN",
  "summary": "concise 1-2 sentence health summary",
  "key_signals": ["notable error, warning, or healthy indicator"],
  "recommended_action": "brief next step or 'None required'"
}
""".strip()


def collect_project_logs(
    projects: dict[str, Any],
    logs_by_project: dict[str, Any] | None = None,
    max_chars_per_project: int = MAX_LOG_CHARS,
) -> dict[str, str]:
    """Gather logs per project from explicit logs_by_project and/or project log files on disk."""
    logs_by_project = logs_by_project or {}
    collected: dict[str, str] = {}

    all_project_names = list(dict.fromkeys([*projects.keys(), *logs_by_project.keys()]))

    for proj_name in all_project_names:
        parts: list[str] = []

        # 1. Include in-memory / config logs if provided
        raw_entry = logs_by_project.get(proj_name)
        if isinstance(raw_entry, list) and raw_entry:
            parts.append("[Config/Memory Logs]\n" + "\n".join(str(x) for x in raw_entry))
        elif isinstance(raw_entry, str) and raw_entry.strip():
            parts.append("[Config/Memory Logs]\n" + raw_entry.strip())

        # 2. Discover log files inside the project folder (e.g., <project>/log/logs.txt or *.log)
        proj_info = projects.get(proj_name, {})
        loc = proj_info.get("location") if isinstance(proj_info, dict) else None
        if loc:
            proj_dir = Path(loc)
            if proj_dir.exists() and proj_dir.is_dir():
                log_files: list[Path] = []
                log_subdir = proj_dir / "log"
                if log_subdir.exists() and log_subdir.is_dir():
                    log_files.extend(sorted(log_subdir.rglob("*")))
                log_files.extend(sorted(proj_dir.glob("*.log")))

                seen: set[Path] = set()
                for lf in log_files:
                    resolved = lf.resolve()
                    if resolved in seen or not lf.is_file():
                        continue
                    if lf.suffix.lower() not in {".log", ".txt", ".out", ".err"}:
                        continue
                    seen.add(resolved)
                    try:
                        text = lf.read_text(encoding="utf-8", errors="replace").strip()
                        if text:
                            parts.append(f"[File: {lf.relative_to(proj_dir)}]\n{text}")
                    except OSError as exc:
                        parts.append(f"[File: {lf.relative_to(proj_dir)}]\n<Read error: {exc}>")

        combined = "\n\n".join(parts).strip()
        if len(combined) > max_chars_per_project:
            combined = "[...truncated earlier logs...]\n" + combined[-max_chars_per_project:]
        collected[proj_name] = combined

    return collected


def _assess_single_project_openai(project_name: str, project_meta: Any, log_text: str) -> dict[str, Any]:
    client = OpenAI()
    user_payload = json.dumps(
        {
            "project": project_name,
            "metadata": project_meta,
            "logs": log_text or "<No logs found>",
        },
        indent=2,
        default=str,
    )
    resp = client.responses.create(
        model=os.getenv("OPENAI_MODEL", OPENAI_MODEL),
        instructions=SYSTEM_INSTRUCTIONS,
        input=user_payload,
    )
    raw = (resp.output_text or "").strip()
    return json.loads(raw)


def _assess_single_project_gemini(project_name: str, project_meta: Any, log_text: str) -> dict[str, Any]:
    client = genai.Client()
    user_payload = json.dumps(
        {
            "project": project_name,
            "metadata": project_meta,
            "logs": log_text or "<No logs found>",
        },
        indent=2,
        default=str,
    )
    resp = client.models.generate_content(
        model=os.getenv("GEMINI_MODEL", GEMINI_MODEL),
        contents=user_payload,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_INSTRUCTIONS,
            response_mime_type="application/json",
        ),
    )
    raw = (resp.text or "").strip()
    return json.loads(raw)


def check_all_projects_health(
    projects: dict[str, Any],
    logs_by_project: dict[str, Any] | None = None,
    provider: str = "openai",
) -> dict[str, Any]:
    """Collect logs per project and return a health report for every project."""
    logs_map = collect_project_logs(projects=projects, logs_by_project=logs_by_project)
    chosen_provider = (provider or "openai").strip().lower()
    report_by_project: dict[str, dict[str, Any]] = {}

    for proj_name, log_text in logs_map.items():
        proj_meta = projects.get(proj_name, {})
        if not log_text.strip():
            report_by_project[proj_name] = {
                "status": "UNKNOWN",
                "summary": "No log entries or log files found for this project.",
                "key_signals": [],
                "recommended_action": "Verify project path or log output configuration.",
            }
            continue

        try:
            if chosen_provider == "gemini":
                assessment = _assess_single_project_gemini(proj_name, proj_meta, log_text)
            else:
                assessment = _assess_single_project_openai(proj_name, proj_meta, log_text)
        except Exception as exc:
            assessment = {
                "status": "UNKNOWN",
                "summary": f"Health assessment error: {exc}",
                "key_signals": [],
                "recommended_action": "Inspect raw log output and API configuration.",
            }

        assessment.setdefault("status", "UNKNOWN")
        assessment.setdefault("summary", "")
        assessment.setdefault("key_signals", [])
        assessment.setdefault("recommended_action", "")
        report_by_project[proj_name] = assessment

    return {
        "provider": chosen_provider,
        "projects": report_by_project,
    }


def format_health_report_text(report: dict[str, Any]) -> str:
    """Render a concise, readable status summary across all checked projects."""
    projects_report = report.get("projects", {})
    if not projects_report:
        return "No projects found to check."

    lines: list[str] = [f"Log Health Report (Provider: {report.get('provider', 'unknown')})", "=" * 54]
    for proj_name, info in projects_report.items():
        status = info.get("status", "UNKNOWN")
        summary = info.get("summary", "")
        action = info.get("recommended_action", "")
        signals = info.get("key_signals", [])
        lines.append(f"\n[{status}] {proj_name}")
        if summary:
            lines.append(f"  Summary: {summary}")
        if signals:
            lines.append(f"  Signals: {', '.join(str(s) for s in signals)}")
        if action:
            lines.append(f"  Next Step: {action}")
    return "\n".join(lines)