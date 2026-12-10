"""Run the log health check on a fixed interval and email a PDF report.

Usage:
    python log_health_reporter.py --config log_health_reporter_config.json
    python log_health_reporter.py --config ... --once
    python log_health_reporter.py --config ... --interval-hours 4
"""

from __future__ import annotations

import argparse
import json
import logging
import os
import signal
import sys
import time
import traceback
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

from dotenv import load_dotenv

from log_health_agent import check_all_projects_health
from log_health_pdf import (
    build_deterministic_summary,
    build_pdf_report,
    gemini_polish_summary,
    normalize_health_report,
    overall_status,
)
from production_api_client import ProductionAPIClient, ProductionAPIError
from project_registry_client import load_workflow_projects
from server_log_collector import collect_project_logs_via_api, format_for_agent

load_dotenv()

logger = logging.getLogger("log_health_reporter")

_STOP = False


# ---------------------------------------------------------------- config
def _resolve_env(value: Any) -> Any:
    if isinstance(value, str) and value.startswith("env:"):
        return os.getenv(value[4:], "")
    if isinstance(value, list):
        resolved = (_resolve_env(v) for v in value)
        # A missing env var resolves to "", which must not become a recipient.
        return [v for v in resolved if v not in ("", None)]
    if isinstance(value, dict):
        return {k: _resolve_env(v) for k, v in value.items()}
    return value


def load_config(path: Path) -> dict:
    if not path.exists():
        raise FileNotFoundError(
            f"Config file not found: {path}. "
            f"Copy log_health_reporter_config.example.json first."
        )
    data = json.loads(path.read_text(encoding="utf-8"))
    return _resolve_env(data)


def _defaults(cfg: dict) -> dict:
    cfg.setdefault("interval_hours", 6)
    cfg.setdefault("run_immediately", True)
    cfg.setdefault("provider", "openai")
    cfg.setdefault("use_gemini_polish", False)
    cfg.setdefault("gemini_model", "gemini-3.8-flash")
    cfg.setdefault("production_api_url", os.getenv("PRODUCTION_API_URL", "http://127.0.0.1:8800"))
    cfg.setdefault("production_api_key", os.getenv("PRODUCTION_API_KEY", ""))
    cfg.setdefault("projects", {})
    cfg.setdefault("logs_by_project", {})
    cfg.setdefault("projects_json_path", None)
    cfg.setdefault("period", {})
    cfg["period"].setdefault("log_since_minutes", 1440)
    cfg["period"].setdefault("errors_since_hours", 24)
    cfg.setdefault("report", {})
    cfg["report"].setdefault("output_dir", "./log_health_reports")
    cfg["report"].setdefault("title", "Log Health Report")
    cfg["report"].setdefault("keep_last", 20)
    cfg.setdefault("email", {})
    cfg["email"].setdefault("to", [])
    cfg["email"].setdefault("cc", [])
    cfg["email"].setdefault("bcc", [])
    cfg["email"].setdefault("subject_template", "[Log Health] {date} — {overall_status}")
    cfg.setdefault("state_file", "./log_health_state.json")
    cfg.setdefault("log_file", "./log_health_reporter.log")
    cfg.setdefault("agent_identity", "Maintenance Agent")
    return cfg


# ---------------------------------------------------------------- state
def _load_state(path: Path) -> dict:
    if not path.exists():
        return {"last_run_at": None}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {"last_run_at": None}


def _save_state(path: Path, state: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(state, indent=2), encoding="utf-8")


# ---------------------------------------------------------------- data pull
def _build_project_registry(cfg: dict) -> dict[str, dict]:
    projects: dict[str, dict] = {}

    if cfg.get("projects_json_path"):
        p = Path(cfg["projects_json_path"])
        if p.exists():
            projects.update(json.loads(p.read_text(encoding="utf-8")))
        else:
            logger.warning("projects_json_path does not exist: %s", p)

    if isinstance(cfg.get("projects"), dict):
        projects.update(cfg["projects"])

    if cfg["production_api_url"] and cfg["production_api_key"]:
        try:
            with ProductionAPIClient(
                base_url=cfg["production_api_url"],
                api_key=cfg["production_api_key"],
            ) as api:
                api_projects = load_workflow_projects(api)
            # API takes precedence for name collisions.
            for name, meta in api_projects.items():
                entry = dict(meta)
                entry.pop("access", None)  # not needed outside codebase investigations
                entry.pop("location", None)
                projects[name] = entry
            logger.info("Loaded %d project(s) from production API.", len(api_projects))
        except (ProductionAPIError, ValueError) as exc:
            logger.error("Production API project load failed: %s", exc)

    return projects


def _collect_logs(cfg: dict, projects: dict[str, dict]) -> tuple[dict, dict]:
    logs_by_project: dict[str, Any] = dict(cfg.get("logs_by_project") or {})
    scan_status: dict[str, bool] = {}

    api_projects = {
        name: meta for name, meta in projects.items() if meta.get("project_id")
    }
    if not api_projects:
        return logs_by_project, scan_status

    if not (cfg["production_api_url"] and cfg["production_api_key"]):
        logger.warning(
            "Remote projects present but PRODUCTION_API_URL / KEY not configured; "
            "falling back to static logs."
        )
        return logs_by_project, scan_status

    try:
        api = ProductionAPIClient(
            base_url=cfg["production_api_url"],
            api_key=cfg["production_api_key"],
        )
    except ValueError as exc:
        logger.error("Cannot build ProductionAPIClient: %s", exc)
        return logs_by_project, scan_status

    try:
        for name, meta in api_projects.items():
            if logs_by_project.get(name):
                scan_status[name] = True
                continue
            try:
                payload = collect_project_logs_via_api(
                    api,
                    meta["project_id"],
                    sources=meta.get("log_sources") or [None],
                    since_minutes=cfg["period"]["log_since_minutes"],
                    since_hours=cfg["period"]["errors_since_hours"],
                )
                logs_by_project[name] = format_for_agent(payload)
                scan_status[name] = payload.get("complete", True)
                logger.info("Fetched logs for %s (complete=%s)",
                            name, scan_status[name])
            except Exception as exc:  # noqa: BLE001
                logs_by_project[name] = f"[Production API log fetch failed: {exc}]"
                scan_status[name] = False
                logger.error("Log fetch failed for %s: %s", name, exc)
    finally:
        api.close()

    return logs_by_project, scan_status


# ---------------------------------------------------------------- email
def _send_email(cfg: dict, *, subject: str, body_text: str, pdf_path: Path) -> None:
    """Hand the message to the report sender, which raises if delivery fails."""
    from email_sender import send_report_email

    send_report_email(
        to=cfg["email"].get("to", []) or [],
        cc=cfg["email"].get("cc", []) or [],
        bcc=cfg["email"].get("bcc", []) or [],
        subject=subject,
        body_text=body_text,
        pdf_path=pdf_path,
    )


# ---------------------------------------------------------------- one cycle
def run_once(cfg: dict, interval_hours: int | None = None) -> dict:
    started = datetime.now()
    logger.info("Starting log health cycle at %s", started.isoformat())

    projects = _build_project_registry(cfg)
    if not projects:
        logger.warning("No projects configured; nothing to assess.")
        return {"status": "no_projects", "count": 0}

    logs_by_project, scan_status = _collect_logs(cfg, projects)

    try:
        raw_report = check_all_projects_health(
            projects=projects,
            logs_by_project=logs_by_project,
            provider=cfg["provider"],
        )
    except Exception as exc:  # noqa: BLE001
        logger.exception("check_all_projects_health failed: %s", exc)
        raw_report = {
            name: {
                "status": "UNKNOWN",
                "summary": f"Health agent failed: {exc}",
                "issues": [str(exc)],
                "recommendations": [
                    "Inspect the scheduler log for the full traceback.",
                    "Re-run the check once the underlying fault is fixed.",
                ],
            }
            for name in projects
        }

    normalised = normalize_health_report(raw_report, projects, scan_status)
    if not normalised:
        # Fall back to a synthetic entry so the report still tells a story.
        normalised = {
            name: {
                "status": "UNKNOWN",
                "summary": "Health agent returned no usable assessment.",
                "issues": [],
                "recommendations": [
                    "Review the raw health agent response in the scheduler log."
                ],
                "raw": raw_report,
                "meta": projects.get(name, {}),
                "scan_complete": scan_status.get(name, True),
            }
            for name in projects
        }

    period_hours = max(1, cfg["period"]["log_since_minutes"] // 60)

    # Optional Gemini polish of the executive summary.
    summary = build_deterministic_summary(normalised, period_hours)
    if cfg.get("use_gemini_polish"):
        try:
            summary = gemini_polish_summary(
                normalised, period_hours, model=cfg["gemini_model"]
            )
            logger.info("Gemini executive summary generated.")
        except Exception as exc:  # noqa: BLE001
            logger.warning("Gemini polish failed, using deterministic summary: %s", exc)

    # Build PDF.
    timestamp = started.strftime("%Y%m%d_%H%M%S")
    output_dir = Path(cfg["report"]["output_dir"]).resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    pdf_path = output_dir / f"log_health_{timestamp}.pdf"

    build_pdf_report(
        normalised,
        pdf_path,
        title=cfg["report"]["title"],
        period_hours=period_hours,
        interval_hours=interval_hours,
        executive_summary=summary,
        generated_at=started,
        agent_identity=cfg.get("agent_identity", ""),
    )
    logger.info("PDF written: %s", pdf_path)

    # Trim old reports.
    keep_last = int(cfg["report"].get("keep_last", 20))
    if keep_last > 0:
        old = sorted(output_dir.glob("log_health_*.pdf"), key=lambda p: p.stat().st_mtime)
        for stale in old[:-keep_last]:
            try:
                stale.unlink()
            except OSError:
                pass

    # Send.
    overall = overall_status(normalised)
    subject = cfg["email"]["subject_template"].format(
        date=started.strftime("%Y-%m-%d"),
        overall_status=overall,
        count=len(normalised),
    )
    body = (
        f"Log health report for {started.strftime('%Y-%m-%d %H:%M')}.\n\n"
        f"Overall status: {overall}\n"
        f"Projects checked: {len(normalised)}\n\n"
        f"{summary}"
    )

    email_status = "sent"
    try:
        _send_email(cfg, subject=subject, body_text=body, pdf_path=pdf_path)
        logger.info("Email sent to %s", cfg["email"].get("to"))
    except Exception as exc:  # noqa: BLE001
        email_status = f"failed: {exc}"
        logger.error("Email send failed: %s", exc)

    return {
        "status": "completed",
        "overall": overall,
        "projects": len(normalised),
        "pdf_path": str(pdf_path),
        "email": email_status,
        "started_at": started.isoformat(),
    }


# ---------------------------------------------------------------- scheduler
def _stop_handler(signum, frame):  # noqa: ARG001
    global _STOP
    logger.info("Stop signal received; finishing current cycle.")
    _STOP = True


def run_forever(cfg: dict) -> None:
    interval_hours = float(cfg["interval_hours"])
    if interval_hours <= 0:
        raise ValueError("interval_hours must be greater than zero.")
    interval = timedelta(hours=interval_hours)

    state_path = Path(cfg["state_file"]).resolve()
    state = _load_state(state_path)

    # Decide first run time.
    last_run = None
    if state.get("last_run_at"):
        try:
            last_run = datetime.fromisoformat(state["last_run_at"])
        except ValueError:
            last_run = None

    now = datetime.now()
    if cfg.get("run_immediately") or last_run is None:
        next_run = now
    else:
        next_run = last_run + interval
        if next_run < now:
            logger.warning(
                "Last run was at %s, more than %s hours ago. Running now.",
                last_run.isoformat(), interval_hours,
            )
            next_run = now

    logger.info("Scheduler started (interval=%s h, next run=%s)",
                interval_hours, next_run.isoformat())

    while not _STOP:
        now = datetime.now()
        if now >= next_run:
            try:
                result = run_once(cfg, interval_hours=int(interval_hours))
                logger.info("Cycle finished: %s", result)
            except Exception:  # noqa: BLE001
                logger.error("Cycle crashed:\n%s", traceback.format_exc())

            state["last_run_at"] = datetime.now().isoformat()
            _save_state(state_path, state)
            next_run = datetime.now() + interval
            logger.info("Next run scheduled for %s", next_run.isoformat())

        # Sleep in 30 s slices so Ctrl+C is responsive.
        remaining = (next_run - datetime.now()).total_seconds()
        time.sleep(min(30, max(1, remaining)))


# ---------------------------------------------------------------- entrypoint
def _build_arg_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--config", default="log_health_reporter_config.json")
    p.add_argument("--once", action="store_true",
                   help="Run one cycle and exit (no scheduling).")
    p.add_argument("--interval-hours", type=float, default=None,
                   help="Override interval_hours from the config.")
    p.add_argument("--log-level", default="INFO")
    return p


def main(argv: list[str] | None = None) -> int:
    args = _build_arg_parser().parse_args(argv)

    logging.basicConfig(
        level=getattr(logging, args.log_level.upper(), logging.INFO),
        format="%(asctime)s %(levelname)-7s %(name)s: %(message)s",
    )

    cfg = _defaults(load_config(Path(args.config)))

    log_file = Path(cfg["log_file"]).resolve()
    log_file.parent.mkdir(parents=True, exist_ok=True)
    fh = logging.FileHandler(log_file, encoding="utf-8")
    fh.setFormatter(logging.Formatter(
        "%(asctime)s %(levelname)-7s %(name)s: %(message)s"
    ))
    logging.getLogger().addHandler(fh)
    logger.info("Logging to %s", log_file)

    if args.interval_hours is not None:
        cfg["interval_hours"] = args.interval_hours

    if args.once:
        result = run_once(cfg, interval_hours=int(cfg["interval_hours"]))
        print(json.dumps(result, indent=2))
        ok = result.get("status") == "completed" and result.get("email") == "sent"
        return 0 if ok else 1

    signal.signal(signal.SIGINT, _stop_handler)
    if hasattr(signal, "SIGTERM"):
        signal.signal(signal.SIGTERM, _stop_handler)

    try:
        run_forever(cfg)
    except KeyboardInterrupt:
        logger.info("Interrupted.")
    return 0


if __name__ == "__main__":
    sys.exit(main())