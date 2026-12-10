from server_log_collector import collect_project_logs_via_api, format_for_agent

from pathlib import Path

from retrieve_context_rag import retrieve_similar_emails
from email_classifier_rag import classify_email

from project_matching_agent import match_projects
from log_investigation_agent import investigate_issue
from codebase_intelligence_agent import investigate_codebase

from maintenance_planning_agent import create_maintenance_plan
from plan_evaluation_agent import evaluate_maintenance_plan

from isolated_workspace_manager import create_isolated_workspace
from repair_orchestrator import run_repair_cycle

from maintenance_reporting_agent import create_maintenance_report
from email_response_agent import draft_email_response

from project_access import RemoteProjectAccess

def normalize_evaluation(evaluation):
    """Standardise the independent plan evaluation."""

    if not isinstance(evaluation, dict):
        return {
            "decision": "REVISE",
            "implementation_allowed": False,
            "evaluation_summary": "Invalid evaluation response.",
            "strengths": [],
            "issues": ["Evaluation response was not a dictionary."],
            "required_changes": ["Obtain a valid plan evaluation."],
            "safety_assessment": "Implementation blocked."
        }

    for key in ("evaluation", "result", "plan_evaluation"):
        nested = evaluation.get(key)

        if isinstance(nested, dict) and "decision" in nested:
            evaluation = nested
            break

    decision = str(evaluation.get("decision", "")).upper()

    if decision not in ("APPROVE", "REVISE", "REJECT"):
        decision = "REVISE"

    implementation_allowed = (
        decision == "APPROVE"
        and evaluation.get("implementation_allowed") is True
    )

    evaluation = dict(evaluation)
    evaluation["decision"] = decision
    evaluation["implementation_allowed"] = implementation_allowed

    if not implementation_allowed and decision == "APPROVE":
        evaluation["decision"] = "REVISE"
        evaluation.setdefault(
            "required_changes",
            ["Explicit implementation approval was not established."]
        )

    return evaluation


def normalize_maintenance_plan(plan_response):
    """Extract and validate the actual maintenance plan."""

    if not isinstance(plan_response, dict):
        raise ValueError("Maintenance planner returned an invalid response.")

    maintenance_plan = plan_response

    for key in ("maintenance_plan", "plan", "result"):
        nested = maintenance_plan.get(key)

        if isinstance(nested, dict):
            maintenance_plan = nested
            break

    if "code_change_required" not in maintenance_plan:
        raise ValueError(
            "Maintenance plan is missing code_change_required."
        )

    if not isinstance(maintenance_plan["code_change_required"], bool):
        raise ValueError(
            "code_change_required must be a Boolean."
        )

    return maintenance_plan


def request_human_approval(
    project_name,
    maintenance_plan,
    plan_evaluation,
    approval_callback=None
):
    """
    Request explicit human approval before implementation.

    If an approval callback is supplied, it must return the Boolean
    True to approve. Otherwise, the user is prompted in the terminal.

    Any invalid response or callback error blocks implementation.
    """

    print("\n" + "=" * 65)
    print("HUMAN APPROVAL REQUIRED")
    print("=" * 65)

    print("Project:", project_name)

    print("\nEvaluator decision:")
    print(plan_evaluation.get("decision"))

    print("\nEvaluation summary:")
    print(plan_evaluation.get("evaluation_summary", "Not provided."))

    print("\nReason for code change:")
    print(maintenance_plan.get("decision_reason", "Not provided."))

    print("\nAffected files:")

    for item in maintenance_plan.get("affected_files", []):
        print("\nFile:", item.get("file"))
        print("Functions:", item.get("functions", []))
        print("Proposed change:", item.get("proposed_change"))
        print("Reason:", item.get("reason"))

    print("\nImplementation steps:")

    for step in maintenance_plan.get("implementation_steps", []):
        print("-", step)

    print("\nPotential side effects:")

    for risk in maintenance_plan.get("potential_side_effects", []):
        print("-", risk)

    print("\nRisks:")

    for risk in maintenance_plan.get("risks", []):
        print("-", risk)

    print("\nTesting strategy:")

    for test in maintenance_plan.get("testing_strategy", []):
        print("-", test)

    print("\nOriginal project files will not be modified.")
    print("Implementation will take place in an isolated workspace.")

    try:
        if approval_callback is not None:
            approved = approval_callback(
                project_name,
                maintenance_plan,
                plan_evaluation
            )

            # Only an explicit Boolean True grants approval.
            if approved is not True:
                approved = False

        else:
            answer = input(
                "\nDo you approve this maintenance plan? (yes/no): "
            ).strip().lower()

            approved = answer in ("yes", "y")

    except Exception as error:
        print("Approval process failed:", error)
        approved = False

    approval_record = {
        "required": True,
        "approved": approved,
        "decision": "APPROVED" if approved else "REJECTED",
        "project": project_name
    }

    print("\nHuman approval:", approval_record["decision"])

    return approval_record


def process_maintenance_email(
    email,
    projects,
    logs_by_project,
    workspace_root,
    provider="openai",
    approval_callback=None,
    api_client=None
):
    
    """
    Complete maintenance workflow.

    Human approval is mandatory before any code implementation.

    The optional approval_callback is intended for automated tests
    and controlled integrations. Without it, terminal approval is
    requested interactively.

    Original project files are never modified.
    Email responses are drafted, never sent automatically.
    """

    # ---- Excel-only registries delegate to excel_workflow ----
    try:
        from excel_workflow import is_excel_project, process_excel_maintenance_email
        _excel = {n: p for n, p in projects.items() if is_excel_project(p)}
        if _excel and set(_excel) == set(projects):
            print("[ROUTER] All registered projects are Excel workbooks — delegating.")
            return process_excel_maintenance_email(
                email=email, projects=_excel, logs_by_project=logs_by_project,
                workspace_root=workspace_root, provider=provider,
                approval_callback=approval_callback, api_client=api_client)
    except ImportError:
        pass
    except Exception as _e:
        print("[ROUTER] Excel dispatch check failed:", _e)

    workflow_results = {
        "status": "started",
        "email_category": None,
        "matched_projects": [],
        "project_results": [],
        "email_responses": [],
        "approval_required": True
    }

    # --------------------------------------------------
    # STEP 1: Retrieve similar emails
    # --------------------------------------------------

    print("\n[1/11] Retrieving similar emails...")

    similar_emails = retrieve_similar_emails(email)

    # --------------------------------------------------
    # STEP 2: Classify email
    # --------------------------------------------------

    print("\n[2/11] Classifying email...")

    classification = classify_email(
        email,
        examples=similar_emails,
        use_rag=True,
        provider=provider
    )

    category = classification["category"]
    workflow_results["email_category"] = category

    print("Category:", category)

    # --------------------------------------------------
    # STEP 3: Match projects
    # --------------------------------------------------

    print("\n[3/11] Matching projects...")

    matching_result = match_projects(
        email=email,
        projects=projects
    )

    matched_projects = matching_result.get(
        "matched_projects", []
    )

    workflow_results["matched_projects"] = matched_projects

    if not matched_projects:
        workflow_results["status"] = "no_project_match"
        workflow_results["reason"] = (
            "No relevant project could be matched to the email."
        )
        return workflow_results

    # --------------------------------------------------
    # STEP 3b: Enrich logs from Production API (optional)
    # --------------------------------------------------
    #
    # matched_projects is a LIST of dicts, each with "name".
    # The full registry metadata (project_id, log_sources) lives
    # in projects[project_name].

    if api_client is not None:
        for matched_project in matched_projects:
            project_name = matched_project.get("name")
            if not project_name:
                continue

            meta = projects.get(project_name) or {}
            project_id = meta.get("project_id")
            if not project_id:
                continue  # Local project: keep on-disk logs.

            try:
                payload = collect_project_logs_via_api(
                    api_client,
                    project_id,
                    sources=meta.get("log_sources") or [None],
                )
                log_text = format_for_agent(payload)
                if not payload.get("complete", True):
                    log_text = (
                        "[EVIDENCE CAVEAT: the production log and "
                        "dependency scan was incomplete "
                        "(scan_limit_reached or unreadable_files). "
                        "Do not assert 'healthy' status.]\n\n"
                        + log_text
                    )
                logs_by_project[project_name] = log_text
            except Exception as exc:
                logs_by_project[project_name] = (
                    f"[Production API log fetch failed for "
                    f"{project_name}: {exc}]"
                )

    # --------------------------------------------------
    # PROCESS EACH MATCHED PROJECT
    # --------------------------------------------------

    for matched_project in matched_projects:

        project_name = matched_project["name"]

        print("\n" + "=" * 60)
        print("PROCESSING PROJECT:", project_name)
        print("=" * 60)

        project = projects[project_name]
        project_id = project.get("project_id")
        is_remote = bool(project_id)

        if is_remote and api_client is None:
            raise ValueError(
                f"Project {project_name} is registered as remote "
                f"(project_id={project_id}) but no api_client was supplied."
            )

        project_access = None

        if is_remote:
            project_access = (
                project.get("access")
                or RemoteProjectAccess(api_client, project_id)
            )
            project_path = None
            project_details = {
                "name": project_name,
                "location": "(remote project)",
                "description": project.get("description", ""),
                "project_id": project_id,
                "remote": True,
            }
        else:
            project_path = Path(project["location"]).resolve()
            project_details = {
                "name": project_name,
                "location": str(project_path),
                "description": project.get("description", ""),
            }

        # Only the codebase investigator needs the access object.
        # Every other agent serialises `project` with json.dumps,
        # so this dict must never be passed to them.
        codebase_project = dict(project_details)
        codebase_project["access"] = project_access

        project_result = {
            "project": project_name,
            "status": "started",
            "remote": is_remote,
        }

        try:

            # ------------------------------------------
            # STEP 4: Investigate production logs
            # ------------------------------------------

            print("\n[4/11] Investigating production logs...")

            logs = logs_by_project.get(project_name, "")

            if is_remote and not logs:
                payload = collect_project_logs_via_api(
                    api_client,
                    project_id,
                    sources=project.get("log_sources") or [None],
                )
                logs = format_for_agent(payload)
                if not payload["complete"]:
                    logs = (
                        "[EVIDENCE CAVEAT: the production log and dependency "
                        "scan was incomplete (scan_limit_reached or unreadable_files). "
                        "Do not assert 'healthy' status; state the limitation.]\n\n"
                        + logs
                    )

            log_investigation = investigate_issue(
                email=email,
                category=category,
                project=project_details,
                logs=logs
            )

            # ------------------------------------------
            # STEP 5: Investigate codebase
            # ------------------------------------------

            print("\n[5/11] Investigating codebase...")

            codebase_investigation = investigate_codebase(
                email=email,
                category=category,
                project=codebase_project,
                logs=logs
            )

            combined_investigation = {
                "log_investigation": log_investigation,
                "codebase_investigation": codebase_investigation
            }

            # ------------------------------------------
            # STEP 6: Create maintenance plan
            # ------------------------------------------

            print("\n[6/11] Creating maintenance plan...")

            plan_response = create_maintenance_plan(
                email=email,
                category=category,
                project=project_details,
                investigation=combined_investigation
            )

            maintenance_plan = normalize_maintenance_plan(
                plan_response
            )

            code_change_required = (
                maintenance_plan["code_change_required"]
            )

            print("Code change required:", code_change_required)

            # ------------------------------------------
            # STEP 7: Independent plan evaluation
            # ------------------------------------------

            print("\n[7/11] Evaluating maintenance plan...")

            raw_evaluation = evaluate_maintenance_plan(
                email=email,
                category=category,
                project=project_details,
                investigation=combined_investigation,
                maintenance_plan=maintenance_plan
            )

            plan_evaluation = normalize_evaluation(
                raw_evaluation
            )

            print("Plan evaluation:", plan_evaluation["decision"])
            print(
                "Evaluator implementation permission:",
                plan_evaluation["implementation_allowed"]
            )

            evaluator_approved = (
                plan_evaluation["decision"] == "APPROVE"
                and plan_evaluation["implementation_allowed"] is True
            )

            # ------------------------------------------
            # HUMAN APPROVAL GATE
            # ------------------------------------------

            print("\n[8/11] Human approval and workspace preparation...")

            if code_change_required and evaluator_approved:

                human_approval = request_human_approval(
                    project_name=project_name,
                    maintenance_plan=maintenance_plan,
                    plan_evaluation=plan_evaluation,
                    approval_callback=approval_callback
                )

            elif code_change_required:

                human_approval = {
                    "required": True,
                    "approved": False,
                    "decision": "BLOCKED",
                    "project": project_name,
                    "reason": "Independent evaluator did not approve the plan."
                }

                print(
                    "Human approval skipped because the evaluator "
                    "did not approve implementation."
                )

            else:

                human_approval = {
                    "required": False,
                    "approved": False,
                    "decision": "NOT_REQUIRED",
                    "project": project_name,
                    "reason": "No code change is required."
                }

                print("No code change required. Human code approval not needed.")

            maintenance_plan["human_approval"] = human_approval

            # The execution evaluation is separate from the
            # independent evaluator's original decision.
            execution_evaluation = dict(plan_evaluation)

            execution_evaluation["human_approval"] = human_approval

            execution_evaluation["implementation_allowed"] = (
                evaluator_approved
                and human_approval["approved"] is True
            )

            approved = (
                execution_evaluation["implementation_allowed"] is True
            )

            # ------------------------------------------
            # Create isolated workspace only after approval
            # ------------------------------------------

            workspace_result = {
                "status": "skipped",
                "workspace_path": None
            }

            if is_remote:

                workspace_result = {
                    "status": "skipped",
                    "workspace_path": None,
                    "reason": (
                        "Project is remote (Production File Access API). "
                        "The API is read-only; no local copy can be created "
                        "for isolated modification."
                    ),
                }
                print(
                    "Remote project detected. Isolated workspace creation "
                    "is not applicable; the plan will be reported but not applied."
                )

            elif code_change_required and approved:

                project_workspace_root = (
                    Path(workspace_root) / project_name
                )

                workspace_result = create_isolated_workspace(
                    project_path=str(project_path),
                    workspace_root=str(project_workspace_root),
                    maintenance_plan=maintenance_plan,
                    evaluation=execution_evaluation
                )

            elif code_change_required:

                print(
                    "Implementation blocked. "
                    "No isolated workspace will be created."
                )

            # ------------------------------------------
            # STEP 9: Modify code and run tests
            # ------------------------------------------

            print("\n[9/11] Running implementation and tests...")

            if is_remote:

                repair_result = {
                    "status": "skipped",
                    "reason": (
                        "Project is remote. The production API is read-only, "
                        "so code modification, isolated test execution and "
                        "repair cycles are not applied. The approved plan "
                        "should be implemented by a human operator with "
                        "write access."
                    ),
                    "repair_attempts": 0,
                    "test_history": [],
                    "modification": {
                        "status": "skipped",
                        "files_modified": []
                    }
                }

            elif (
                code_change_required
                and approved
                and workspace_result.get("status") == "created"
            ):

                repair_result = run_repair_cycle(
                    workspace_path=workspace_result["workspace_path"],
                    maintenance_plan=maintenance_plan,
                    evaluation=execution_evaluation
                )

            else:

                if not code_change_required:
                    skip_reason = "No code change required."

                elif not evaluator_approved:
                    skip_reason = "Independent evaluator did not approve the plan."

                elif not human_approval["approved"]:
                    skip_reason = "Human approval was rejected or not obtained."

                else:
                    skip_reason = "Isolated workspace creation failed."

                repair_result = {
                    "status": "skipped",
                    "reason": skip_reason,
                    "repair_attempts": 0,
                    "test_history": [],
                    "modification": {
                        "status": "skipped",
                        "files_modified": []
                    }
                }

            modification_result = repair_result.get(
                "modification",
                {
                    "status": "skipped",
                    "files_modified": []
                }
            )

            # ------------------------------------------
            # STEP 10: Generate maintenance report
            # ------------------------------------------

            print("\n[10/11] Generating maintenance report...")

            report_result = create_maintenance_report(
                email=email,
                category=category,
                project=project_details,
                codebase_investigation=codebase_investigation,
                maintenance_plan=maintenance_plan,
                plan_evaluation=execution_evaluation,
                workspace_result=workspace_result,
                modification_result=modification_result,
                repair_result=repair_result
            )

            maintenance_report = report_result["report"]

            # ------------------------------------------
            # STEP 11: Draft professional email
            # ------------------------------------------

            print("\n[11/11] Drafting email response...")

            email_response = draft_email_response(
                email=email,
                category=category,
                investigation=maintenance_report,
                fix_status=maintenance_report["final_status"],
                provider=provider
            )

            # ------------------------------------------
            # Save project results
            # ------------------------------------------

            project_result.update({
                "status": "completed",
                "log_investigation": log_investigation,
                "codebase_investigation": codebase_investigation,
                "maintenance_plan": maintenance_plan,
                "plan_evaluation": plan_evaluation,
                "human_approval": human_approval,
                "workspace_result": workspace_result,
                "modification_result": modification_result,
                "repair_result": repair_result,
                "maintenance_report": maintenance_report,
                "email_response": email_response
            })

            workflow_results["email_responses"].append({
                "project": project_name,
                "response": email_response,
                "approval_required": True
            })

        except Exception as error:

            project_result["status"] = "failed"
            project_result["error"] = str(error)

            print(
                f"\nERROR processing {project_name}: {error}"
            )

        workflow_results["project_results"].append(
            project_result
        )

    # --------------------------------------------------
    # FINAL WORKFLOW STATUS
    # --------------------------------------------------

    project_statuses = [
        result["status"]
        for result in workflow_results["project_results"]
    ]

    if project_statuses and all(
        status == "completed"
        for status in project_statuses
    ):
        workflow_results["status"] = "completed"

    elif any(
        status == "completed"
        for status in project_statuses
    ):
        workflow_results["status"] = "partially_completed"

    else:
        workflow_results["status"] = "failed"

    print("\n" + "=" * 60)
    print("MAINTENANCE WORKFLOW FINISHED")
    print("=" * 60)

    print("Workflow status:", workflow_results["status"])
    print("Projects processed:", len(project_statuses))
    print(
        "Email drafts created:",
        len(workflow_results["email_responses"])
    )
    print("Human approval required before code implementation.")

    return workflow_results
