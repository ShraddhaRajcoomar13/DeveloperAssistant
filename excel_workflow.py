"""Email-triggered, connection-stripped Excel maintenance workflow.

Reuses: retrieve_similar_emails, classify_email, match_projects,
request_human_approval, normalize_evaluation, create_isolated_workspace,
draft_email_response — all from the existing pipeline.
"""
from __future__ import annotations
from pathlib import Path

from retrieve_context_rag import retrieve_similar_emails
from email_classifier_rag import classify_email
from project_matching_agent import match_projects

from maintenance_workflow import (
    normalize_evaluation, request_human_approval,
)
from isolated_workspace_manager import create_isolated_workspace
from email_response_agent import draft_email_response

from excel_intelligence_agent import investigate_workbook
from excel_maintenance_planning_agent import create_excel_maintenance_plan
from excel_plan_evaluation_agent import evaluate_excel_plan
from excel_repair_orchestrator import run_excel_repair_cycle
from excel_sandbox import strip_external_connections, verify_unconnected


EXCEL_EXTS = {".xlsx", ".xlsm"}
KIND_HINTS = {"excel", "xlsx", "xlsm", "workbook", "report"}


def is_excel_project(project: dict) -> bool:
    kind = (project.get("kind") or project.get("type") or "").lower()
    if kind in KIND_HINTS: return True
    loc = project.get("location") or project.get("path")
    if not loc: return False
    root = Path(loc)
    if not root.exists(): return False
    return any(next(root.rglob(f"*{ext}"), None) is not None for ext in EXCEL_EXTS)


def _ensure_unconnected(workspace: Path, workbook_rel: str) -> dict:
    target = (Path(workspace) / workbook_rel).resolve()
    if not target.exists():
        return {"path": str(target), "unconnected": False,
                "issues": ["workbook missing in isolated workspace"]}
    ok, issues = verify_unconnected(target)
    if not ok:
        strip_external_connections(target)
        ok, issues = verify_unconnected(target)
    return {"path": str(target), "unconnected": ok, "issues": issues}


def _normalize_evaluation_delegated(raw):
    return normalize_evaluation(raw)


def _build_deterministic_report(project, investigation, plan, evaluation,
                                 workspace, repair, unconnected):
    final_status = {
        "success": "FIXED",
        "failed": "FIX_FAILED",
        "exhausted": "FIX_FAILED",
        "skipped": "NO_CHANGE",
    }.get(repair.get("status", ""), "UNKNOWN")
    return {
        "final_status": final_status,
        "project": project.get("name"),
        "issue_summary": investigation.get("issue_summary", ""),
        "operations_applied": (repair.get("modification") or {}).get("operations_applied", 0),
        "unconnected_check": unconnected,
        "evaluation": evaluation.get("evaluation_summary", ""),
        "verification": (repair.get("test_history") or [{}])[-1].get("verification", {}),
    }


def process_excel_maintenance_email(
    email, projects, logs_by_project, workspace_root,
    provider="openai", approval_callback=None, api_client=None,
    category=None, matched_projects=None,
):
    workflow_results = {
        "status": "started", "email_category": None, "matched_projects": [],
        "project_results": [], "email_responses": [], "approval_required": True,
    }

    if category is None:
        similar = retrieve_similar_emails(email)
        classification = classify_email(email, examples=similar, use_rag=True, provider=provider)
        category = classification["category"]
    workflow_results["email_category"] = category

    if matched_projects is None:
        matching = match_projects(email=email, projects=projects)
        matched_projects = matching.get("matched_projects", [])
    workflow_results["matched_projects"] = matched_projects

    if not matched_projects:
        workflow_results["status"] = "no_project_match"
        workflow_results["reason"] = "No relevant project could be matched to the email."
        return workflow_results

    for match in matched_projects:
        project_name = match["name"]
        project = projects.get(project_name, {})
        project_result = {"project": project_name, "is_excel": True, "status": "started"}

        try:
            print(f"\n[EXCEL] Investigating workbook for {project_name}...")
            investigation = investigate_workbook(email, category, project)
            project_result["excel_investigation"] = investigation
            if investigation.get("error"):
                project_result["status"] = "investigation_failed"
                project_result["error"] = investigation["error"]
                workflow_results["project_results"].append(project_result)
                continue

            print(f"[EXCEL] Creating maintenance plan for {project_name}...")
            plan_response = create_excel_maintenance_plan(email, category, project, investigation)
            maintenance_plan = plan_response["maintenance_plan"]
            project_result["maintenance_plan"] = maintenance_plan

            print(f"[EXCEL] Evaluating plan for {project_name}...")
            raw_evaluation = evaluate_excel_plan(
                email, category, project, investigation, maintenance_plan)
            plan_evaluation = _normalize_evaluation_delegated(raw_evaluation)
            project_result["plan_evaluation"] = plan_evaluation

            code_change_required = bool(maintenance_plan.get("code_change_required"))
            evaluator_approved = (
                plan_evaluation.get("decision") == "APPROVE"
                and plan_evaluation.get("implementation_allowed") is True
            )

            if code_change_required and evaluator_approved:
                human_approval = request_human_approval(
                    project_name=project_name,
                    maintenance_plan=maintenance_plan,
                    plan_evaluation=plan_evaluation,
                    approval_callback=approval_callback,
                )
            elif code_change_required:
                human_approval = {"required": True, "approved": False,
                                  "decision": "BLOCKED", "project": project_name,
                                  "reason": "Independent evaluator did not approve the plan."}
            else:
                human_approval = {"required": False, "approved": False,
                                  "decision": "NOT_REQUIRED", "project": project_name,
                                  "reason": "No workbook change is required."}

            maintenance_plan["human_approval"] = human_approval
            project_result["human_approval"] = human_approval

            execution_evaluation = dict(plan_evaluation)
            execution_evaluation["human_approval"] = human_approval
            execution_evaluation["implementation_allowed"] = (
                evaluator_approved and human_approval["approved"] is True)
            approved = execution_evaluation["implementation_allowed"]

            workspace_result = {"status": "skipped", "workspace_path": None}
            unconnected = {}
            repair_result = {"status": "skipped", "reason": "no execution",
                             "modification": {"status": "skipped", "files_modified": []},
                             "test_history": []}

            if code_change_required and approved:
                project_workspace_root = Path(workspace_root) / project_name
                workspace_result = create_isolated_workspace(
                    project_path=str(project.get("location")),
                    workspace_root=str(project_workspace_root),
                    maintenance_plan=maintenance_plan,
                    evaluation=execution_evaluation,
                )
                if workspace_result.get("status") == "created":
                    ws_path = Path(workspace_result["workspace_path"])
                    workbook_rel = maintenance_plan.get("workbook")
                    if workbook_rel:
                        unconnected = _ensure_unconnected(ws_path, workbook_rel)
                        project_result["unconnected_check"] = unconnected
                    repair_result = run_excel_repair_cycle(
                        ws_path, maintenance_plan, execution_evaluation)
            elif code_change_required:
                repair_result["reason"] = "Implementation blocked by evaluation or approval."
            else:
                repair_result["reason"] = "No workbook change required."

            project_result["workspace_result"] = workspace_result
            project_result["repair_result"] = repair_result
            project_result["modification_result"] = repair_result.get(
                "modification", {"status": "skipped", "files_modified": []})

            report = _build_deterministic_report(
                project, investigation, maintenance_plan, plan_evaluation,
                workspace_result, repair_result, unconnected)
            project_result["maintenance_report"] = report

            email_response = draft_email_response(
                email=email, category=category,
                investigation=report,
                fix_status=report["final_status"],
                provider=provider,
            )
            project_result["email_response"] = email_response
            workflow_results["email_responses"].append({
                "project": project_name, "response": email_response,
                "approval_required": True,
            })

            project_result["status"] = "completed"

        except Exception as exc:
            project_result["status"] = "failed"
            project_result["error"] = f"{type(exc).__name__}: {exc}"

        workflow_results["project_results"].append(project_result)

    statuses = [pr["status"] for pr in workflow_results["project_results"]]
    if statuses and all(s == "completed" for s in statuses):
        workflow_results["status"] = "completed"
    elif any(s == "completed" for s in statuses):
        workflow_results["status"] = "partially_completed"
    else:
        workflow_results["status"] = "failed"

    return workflow_results
