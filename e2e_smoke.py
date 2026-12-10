"""Live end-to-end smoke test for the email triage / maintenance platform.

This exercises the real integrations (production API, Office 365, ChromaDB,
OpenAI/Gemini) and the real workflows. It is NOT collected by pytest; run it
manually when you need confidence that the app works end to end.

    python e2e_smoke.py                 # everything, including one email to self
    python e2e_smoke.py --no-email      # skip the real send
    python e2e_smoke.py --no-maintenance

Exit code 0 means every enabled stage passed. Verbose workflow output is
appended to `e2e_smoke.log`.
"""

from __future__ import annotations

import argparse
import contextlib
import os
import sys
import time
import traceback
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from dotenv import load_dotenv

load_dotenv()

for _stream in (sys.stdout, sys.stderr):
    if hasattr(_stream, "reconfigure"):
        _stream.reconfigure(encoding="utf-8", errors="replace")

BASE_DIR = Path(__file__).resolve().parent
LOG_PATH = BASE_DIR / "e2e_smoke.log"

TRIAGE_EMAIL = """Subject: STTT import failed overnight

Good morning,

The STTT import failed overnight with a database timeout and no records were
loaded for yesterday. Please investigate and let us know what happened.

Thanks,
Operations
"""

MAINTENANCE_EMAIL = """Subject: STTT import fails when the database connection times out

Good morning,

Our overnight STTT import keeps failing after a database timeout and yesterday's
data never loaded. Please investigate the code path and tell us what needs to
change. Do not deploy anything without approval.

Thanks,
Operations
"""

REQUIRED_ENV = (
    "OPENAI_API_KEY",
    "GEMINI_API_KEY",
    "PRODUCTION_API_URL",
    "PRODUCTION_API_KEY",
    "O365_CLIENT_ID",
    "O365_CLIENT_SECRET",
    "EMAIL_TOKEN_FILE",
)


def _capture(label, func):
    """Run func, sending its chatter to e2e_smoke.log instead of the console."""
    with LOG_PATH.open("a", encoding="utf-8") as log:
        log.write(f"\n\n===== {label} =====\n")
        with contextlib.redirect_stdout(log):
            return func()


def _brief(text, limit=110):
    text = " ".join(str(text).split())
    return text if len(text) <= limit else text[: limit - 1] + "…"


def stage_environment(ctx):
    missing = [name for name in REQUIRED_ENV if not os.getenv(name)]
    if missing:
        raise RuntimeError(f"missing environment variables: {', '.join(missing)}")

    from production_api_client import ProductionAPIClient
    from project_registry_client import load_workflow_projects

    api = ProductionAPIClient(
        base_url=os.environ["PRODUCTION_API_URL"],
        api_key=os.environ["PRODUCTION_API_KEY"],
    )
    ctx["api"] = api

    health = api.health()
    if health.get("status") != "ok":
        raise RuntimeError(f"production API health is not ok: {health}")

    projects = load_workflow_projects(api)
    if "sttt" not in projects:
        raise RuntimeError(f"sttt missing from the registry: {sorted(projects)}")
    ctx["projects"] = projects

    return f"API ok | {len(projects)} projects loaded"


def stage_imports(ctx):
    import ast
    import importlib

    failures = []
    non_python = []
    skipped = {"e2e_smoke"}
    for path in sorted(BASE_DIR.glob("*.py")):
        if path.stem.startswith("test_") or path.stem in skipped:
            continue
        try:
            ast.parse(path.read_text(encoding="utf-8"))
        except SyntaxError:
            # e.g. email_agent_action.py is a prose note saved with a .py name.
            non_python.append(path.name)
            continue
        try:
            importlib.import_module(path.stem)
        except Exception as exc:  # noqa: BLE001
            failures.append(f"{path.name}: {exc}")

    if failures:
        raise RuntimeError("import failures:\n  " + "\n  ".join(failures))

    detail = "all platform modules import cleanly"
    if non_python:
        detail += f" (not Python, skipped: {', '.join(non_python)})"
    return detail


def stage_api_data(ctx):
    from server_log_collector import collect_project_logs_via_api, format_for_agent

    api = ctx["api"]
    project = ctx["projects"]["sttt"]

    files = api.get_files("sttt")
    repo_map = project["access"].read_repository_map()
    if not repo_map.startswith("# Repository Discovery Map"):
        raise RuntimeError(f"unexpected repository map: {_brief(repo_map)}")

    payload = collect_project_logs_via_api(
        api,
        "sttt",
        sources=project.get("log_sources") or [None],
    )
    logs = format_for_agent(payload)
    if not logs.strip():
        raise RuntimeError("production API returned no logs for sttt")
    ctx["sttt_logs"] = logs

    return (
        f"{len(files)} files | map {len(repo_map):,} chars | "
        f"logs {len(logs):,} chars (complete={payload.get('complete')})"
    )


def stage_rag(ctx):
    from retrieve_context_rag import retrieve_similar_emails

    examples = retrieve_similar_emails(TRIAGE_EMAIL)
    if not isinstance(examples, list):
        raise RuntimeError(f"expected a list, got {type(examples)!r}")
    ctx["rag_examples"] = examples
    return f"{len(examples)} similar email(s) retrieved"


def stage_mail_read(ctx):
    from email_reader import fetch_recent_emails

    messages = fetch_recent_emails(days=3, max_items=3)
    ctx["messages"] = messages
    if messages:
        subjects = "; ".join(_brief(m.get("subject", "(no subject)"), 40) for m in messages)
    else:
        subjects = "mailbox returned no messages in the last 3 days"
    return f"{len(messages)} message(s): {subjects}"


def stage_triage(ctx):
    from email_workflow import process_email
    from email_classifier_rag import CATEGORIES

    result = _capture(
        "triage workflow",
        lambda: process_email(
            email=TRIAGE_EMAIL,
            projects=ctx["projects"],
            logs_by_project={"sttt": ctx["sttt_logs"]},
            provider="openai",
        ),
    )
    ctx["triage_result"] = result

    if result.get("status") != "completed":
        raise RuntimeError(f"triage status: {result.get('status')}")
    if result.get("category") not in CATEGORIES:
        raise RuntimeError(f"invalid category: {result.get('category')}")
    if not result.get("matched_projects"):
        raise RuntimeError("triage matched no projects")
    draft = result.get("email_response") or {}
    if not draft.get("subject") or not draft.get("response"):
        raise RuntimeError("triage produced no draft reply")

    names = ", ".join(item.get("name", "?") for item in result["matched_projects"])
    return (
        f"category={result['category']} | matched={names} | "
        f"draft={len(draft['response'])} chars"
    )


def stage_maintenance(ctx):
    from maintenance_workflow import process_maintenance_email

    result = _capture(
        "maintenance workflow",
        lambda: process_maintenance_email(
            email=MAINTENANCE_EMAIL,
            projects=ctx["projects"],
            logs_by_project={},
            workspace_root=BASE_DIR / "maintenance_workspace",
            provider="openai",
            approval_callback=lambda *_: False,  # deny: never apply anything
            api_client=ctx["api"],
        ),
    )
    ctx["maintenance_result"] = result

    if result.get("status") not in {"completed", "partially_completed"}:
        raise RuntimeError(
            f"maintenance status: {result.get('status')} "
            f"({result.get('reason', 'no reason')})"
        )
    if not result.get("matched_projects"):
        raise RuntimeError("maintenance matched no projects")
    responses = result.get("email_responses") or []
    if not responses:
        raise RuntimeError("maintenance produced no draft replies")

    project_states = ", ".join(
        f"{item.get('project')}={item.get('status')}"
        for item in result.get("project_results", [])
    )
    return f"status={result['status']} | {project_states} | {len(responses)} draft(s)"


def stage_log_health(ctx):
    from log_health_agent import check_all_projects_health
    from log_health_pdf import build_pdf_report, normalize_health_report

    meta = {
        key: value
        for key, value in ctx["projects"]["sttt"].items()
        if key not in {"access", "location"}
    }
    report = _capture(
        "log health assessment",
        lambda: check_all_projects_health(
            projects={"sttt": meta},
            logs_by_project={"sttt": ctx["sttt_logs"]},
            provider="openai",
        ),
    )

    normalised = normalize_health_report(report)
    pdf_path = BASE_DIR / "log_health_reports" / "e2e_smoke.pdf"
    build_pdf_report(
        normalised,
        pdf_path,
        title="E2E Smoke Report",
        period_hours=24,
        agent_identity="E2E Smoke Test",
    )
    if not pdf_path.exists() or pdf_path.stat().st_size == 0:
        raise RuntimeError(f"PDF was not written: {pdf_path}")
    ctx["pdf_path"] = pdf_path

    status = normalised.get("sttt", {}).get("status", "UNKNOWN")
    return f"status={status} | PDF {pdf_path.stat().st_size:,} bytes"


def stage_email(ctx):
    from email_sender import send_report_email

    recipient = os.getenv("E2E_EMAIL_TO") or os.getenv("REPORT_EMAIL_TO")
    if not recipient:
        raise RuntimeError("set E2E_EMAIL_TO (or REPORT_EMAIL_TO) to test the send path")
    send_report_email(
        to=[recipient],
        cc=[],
        bcc=[],
        subject="[E2E] Workflow Studio smoke test",
        body_text=(
            "Automated end-to-end smoke test.\n\n"
            "If you received this with the attached PDF, the Office 365 send path works."
        ),
        pdf_path=ctx["pdf_path"],
    )
    return f"sent to {recipient} with the PDF attached"


def stage_gui(ctx):
    from PySide6.QtWidgets import QApplication

    from workflow_studio import WorkflowStudio

    app = QApplication.instance() or QApplication([])
    studio = WorkflowStudio()
    ctx["gui"] = studio

    if studio.provider_combo.currentText() not in {"openai", "gemini"}:
        raise RuntimeError("provider combo not initialised")

    studio._on_workflow_finished(ctx["triage_result"])
    triage_text = studio.response_output.toPlainText()
    if "Subject:" not in triage_text:
        raise RuntimeError("triage result did not render a subject line")

    maintenance_result = ctx.get("maintenance_result") or {
        "status": "completed",
        "email_category": "ETL_Job_Failure",
        "matched_projects": [{"name": "sttt"}],
        "email_responses": [
            {
                "project": "sttt",
                "response": {
                    "provider": "openai",
                    "subject": "Re: STTT import",
                    "response": "The plan is pending approval.",
                },
                "approval_required": True,
            }
        ],
    }
    studio._on_workflow_finished(maintenance_result)
    maintenance_text = studio.response_output.toPlainText()
    if "---" not in maintenance_text or "Subject:" not in maintenance_text:
        raise RuntimeError("maintenance result did not render per-project drafts")

    studio.close()

    return "window builds offscreen | triage and maintenance results render"


STAGES = [
    ("environment", stage_environment),
    ("imports", stage_imports),
    ("production API", stage_api_data),
    ("RAG retrieval", stage_rag),
    ("mailbox read", stage_mail_read),
    ("triage workflow", stage_triage),
    ("maintenance workflow", stage_maintenance),
    ("log health + PDF", stage_log_health),
    ("mail send", stage_email),
    ("desktop UI", stage_gui),
]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--no-email", action="store_true", help="skip the real send")
    parser.add_argument(
        "--no-maintenance", action="store_true", help="skip the maintenance workflow"
    )
    args = parser.parse_args(argv)

    ctx = {}
    results = []
    started = time.perf_counter()

    try:
        for name, stage in STAGES:
            if name == "mail send" and args.no_email:
                results.append((name, None, "skipped"))
                continue
            if name == "maintenance workflow" and args.no_maintenance:
                results.append((name, None, "skipped"))
                continue

            print(f"\n=== {name} ===")
            stage_start = time.perf_counter()
            try:
                detail = stage(ctx)
            except Exception:
                elapsed = time.perf_counter() - stage_start
                print(f"FAIL  {name}  ({elapsed:.1f}s)")
                traceback.print_exc()
                results.append((name, False, "see traceback"))
                break
            elapsed = time.perf_counter() - stage_start
            print(f"PASS  {name}  ({elapsed:.1f}s) — {detail}")
            results.append((name, True, detail))
    finally:
        api = ctx.get("api")
        if api is not None:
            api.close()

    total = time.perf_counter() - started
    print("\n" + "=" * 60)
    print("E2E SUMMARY")
    print("=" * 60)
    passed = failed = skipped = 0
    for name, ok, detail in results:
        if ok is None:
            skipped += 1
            status = "SKIP"
        elif ok:
            passed += 1
            status = "PASS"
        else:
            failed += 1
            status = "FAIL"
        print(f"{status:4}  {name:24}  {_brief(detail, 90)}")

    print(f"\n{passed} passed, {failed} failed, {skipped} skipped in {total:.1f}s")
    if failed:
        print(f"Verbose workflow output: {LOG_PATH}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())

