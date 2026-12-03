
import tempfile
from pathlib import Path
import json

from repo_map import build_repo_map
from maintenance_workflow import process_maintenance_email


# --------------------------------------------------
# STEP 1: Create a temporary defective project
# --------------------------------------------------

temporary_directory = tempfile.TemporaryDirectory()

base_path = Path(temporary_directory.name)

project_path = base_path / "Invoice_Calculator"
project_path.mkdir()

workspace_root = base_path / "maintenance_workspaces"


# Deliberately incorrect calculation:
# Addition instead of multiplication.

calculator_code = """
def calculate_total(price, quantity):
    return price + quantity
"""

(project_path / "calculator.py").write_text(
    calculator_code,
    encoding="utf-8"
)


# Test expects multiplication.

test_code = """
from calculator import calculate_total


def test_calculate_total():
    assert calculate_total(10, 3) == 30


def test_zero_quantity():
    assert calculate_total(10, 0) == 0


def test_single_quantity():
    assert calculate_total(10, 1) == 10
"""

(project_path / "test_calculator.py").write_text(
    test_code,
    encoding="utf-8"
)


# --------------------------------------------------
# STEP 2: Generate the existing recursive repo map
# --------------------------------------------------

print("\nGenerating repository map...")

build_repo_map(
    root=str(project_path),
    output_file=str(project_path / "REPO_MAP.md")
)

print("Repository map created.")


# --------------------------------------------------
# STEP 3: Define the incoming email
# --------------------------------------------------

email = """
Subject: Incorrect invoice calculation

The Invoice Calculator is producing incorrect totals.

For example, when the unit price is 10 and the quantity
is 3, the expected invoice total is 30.

The application currently returns 13.

Please investigate the cause and correct the calculation.
"""


# --------------------------------------------------
# STEP 4: Register the temporary project
# --------------------------------------------------

projects = {
    "Invoice_Calculator": {
        "location": str(project_path),
        "description": (
            "A Python application that calculates invoice totals "
            "using unit prices and quantities."
        )
    }
}


logs_by_project = {
    "Invoice_Calculator": """
    2026-12-03 09:00:00 INFO Starting invoice calculation
    2026-12-03 09:00:01 INFO Price: 10
    2026-12-03 09:00:01 INFO Quantity: 3
    2026-12-03 09:00:02 ERROR Expected total: 30
    2026-12-03 09:00:02 ERROR Actual total: 13
    """
}


# --------------------------------------------------
# STEP 5: Run the complete maintenance workflow
# --------------------------------------------------

print("\nStarting code-defect maintenance workflow...\n")

result = process_maintenance_email(
    approval_callback=lambda project, plan, evaluation: True,
    email=email,
    projects=projects,
    logs_by_project=logs_by_project,
    workspace_root=str(workspace_root)
)


# --------------------------------------------------
# STEP 6: Display results
# --------------------------------------------------

print("\n========== CODE DEFECT WORKFLOW SUMMARY ==========")

print("\nWorkflow Status:", result["status"])

print("\nEmail Category:", result["email_category"])

for project_result in result["project_results"]:

    print("\nProject:", project_result["project"])
    print("Project Status:", project_result["status"])

    if project_result["status"] != "completed":
        print("Error:", project_result.get("error"))
        continue

    print(
        "\nPlan Evaluation:",
        project_result["plan_evaluation"]["decision"]
    )

    print(
        "Implementation Allowed:",
        project_result["plan_evaluation"]["implementation_allowed"]
    )

    print(
        "\nWorkspace:",
        project_result["workspace_result"]
    )

    print(
        "\nModification:",
        json.dumps(
            project_result["modification_result"],
            indent=2
        )
    )

    repair_result = project_result["repair_result"]

    print("\nRepair Status:", repair_result["status"])

    print(
        "Repair Attempts:",
        repair_result.get("repair_attempts", 0)
    )

    print("\nTest History:")
    print(
        json.dumps(
            repair_result.get("test_history", []),
            indent=2
        )
    )

    report = project_result["maintenance_report"]

    print("\nFinal Maintenance Status:", report["final_status"])

    print("\nMaintenance Summary:")
    print(report["final_summary"])

    response = project_result["email_response"]

    print("\n========== EMAIL DRAFT ==========")
    print("Subject:", response["subject"])
    print(response["response"])


# --------------------------------------------------
# STEP 7: Verify original project was not modified
# --------------------------------------------------

original_code = (
    project_path / "calculator.py"
).read_text(encoding="utf-8")

print("\n========== ISOLATION VERIFICATION ==========")

print("Original calculator.py:")
print(original_code)

assert "return price + quantity" in original_code, (
    "ERROR: Original project was modified!"
)

print("\nOriginal project remains unchanged.")


# --------------------------------------------------
# STEP 8: Verify workflow outcome
# --------------------------------------------------

assert result["status"] == "completed", (
    "Maintenance workflow did not complete."
)

project_result = result["project_results"][0]

assert project_result["status"] == "completed"

assert (
    project_result["plan_evaluation"]["decision"] == "APPROVE"
), "Maintenance plan was not approved."

assert (
    project_result["repair_result"]["status"] == "success"
), "Code repair or testing failed."

assert (
    project_result["maintenance_report"]["final_status"] == "SUCCESS"
), "Maintenance report did not record success."

print("\nALL WORKFLOW ASSERTIONS PASSED.")

temporary_directory.cleanup()
