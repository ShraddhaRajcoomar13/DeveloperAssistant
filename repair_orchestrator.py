
from copy import deepcopy

from code_modification_agent import modify_project_code
from automated_test_runner import run_tests


MAX_REPAIR_ATTEMPTS = 3


def run_repair_cycle(
    workspace_path,
    maintenance_plan,
    evaluation
):
    # Approval checks
    if evaluation.get("decision") != "APPROVE":
        raise PermissionError(
            "Repair cycle blocked: maintenance plan not approved."
        )

    if not evaluation.get("implementation_allowed", False):
        raise PermissionError(
            "Repair cycle blocked: implementation not allowed."
        )

    if not maintenance_plan.get("code_change_required", False):
        return {
            "status": "skipped",
            "reason": "No code changes are required.",
            "test_history": [],
            "repair_attempts": 0
        }

    history = []
    repair_attempts = 0

    current_plan = deepcopy(maintenance_plan)

    # Initial implementation
    print("\n========== INITIAL IMPLEMENTATION ==========")

    try:
        modification = modify_project_code(
            workspace_path,
            current_plan,
            evaluation
        )

    except Exception as error:
        return {
            "status": "modification_failed",
            "reason": str(error),
            "test_history": history,
            "repair_attempts": repair_attempts
        }

    if modification.get("status") != "completed":
        return {
            "status": "modification_failed",
            "reason": "Initial code modification was not completed.",
            "modification": modification,
            "test_history": history,
            "repair_attempts": repair_attempts
        }

    if not modification.get("files_modified"):
        return {
            "status": "modification_failed",
            "reason": "No files were modified despite code changes being required.",
            "modification": modification,
            "test_history": history,
            "repair_attempts": repair_attempts
        }

    # Initial test plus up to three repair cycles
    for attempt in range(1, MAX_REPAIR_ATTEMPTS + 2):

        print(f"\n========== TEST ATTEMPT {attempt} ==========")

        test_result = run_tests(
            workspace_path,
            attempt=attempt
        )

        history.append({
            "attempt": attempt,
            "status": test_result["status"],
            "failure_details": test_result["failure_details"],
            "files_modified": modification["files_modified"]
        })

        # Only an explicit passing result counts as success.
        if test_result["status"] == "passed":

            return {
                "status": "success",
                "reason": "All tests passed.",
                "modification": modification,
                "test_history": history,
                "repair_attempts": repair_attempts
            }

        # Stop if the repair limit has been reached.
        if repair_attempts >= MAX_REPAIR_ATTEMPTS:

            return {
                "status": "failed",
                "reason": "Maximum repair attempts reached.",
                "modification": modification,
                "test_history": history,
                "repair_attempts": repair_attempts
            }

        # Prepare feedback for the next modification.
        repair_attempts += 1

        print(
            f"\nTest failure detected. "
            f"Starting repair {repair_attempts} of "
            f"{MAX_REPAIR_ATTEMPTS}."
        )

        current_plan.setdefault(
            "implementation_steps", []
        ).append(
            "REPAIR FEEDBACK FROM PREVIOUS TEST RUN:\n"
            + test_result["failure_details"]
            + "\nCorrect the identified failure while "
              "preserving the approved maintenance requirements."
        )

        try:
            modification = modify_project_code(
                workspace_path,
                current_plan,
                evaluation
            )

        except Exception as error:
            return {
                "status": "repair_failed",
                "reason": str(error),
                "test_history": history,
                "repair_attempts": repair_attempts
            }

        if modification.get("status") != "completed":
            return {
                "status": "repair_failed",
                "reason": "Code modification did not complete.",
                "modification": modification,
                "test_history": history,
                "repair_attempts": repair_attempts
            }

        if not modification.get("files_modified"):
            return {
                "status": "repair_failed",
                "reason": "Repair agent produced no file modifications.",
                "modification": modification,
                "test_history": history,
                "repair_attempts": repair_attempts
            }

    return {
        "status": "failed",
        "reason": "Repair cycle ended without successful tests.",
        "test_history": history,
        "repair_attempts": repair_attempts
    }
