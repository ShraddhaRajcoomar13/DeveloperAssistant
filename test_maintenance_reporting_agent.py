
from maintenance_reporting_agent import create_maintenance_report


email = """
Subject: Incorrect invoice total

The invoice calculation is incorrect.
The total should be price multiplied by quantity.
"""

category = "App_Logic_Change"

project = {
    "name": "Invoice_Calculator",
    "location": "isolated_workspace",
    "description": "Calculates invoice totals."
}

codebase_investigation = {
    "files_inspected": [
        "calculator.py"
    ],
    "investigation": (
        "The calculate_total function uses addition "
        "instead of multiplication."
    ),
    "status": "completed"
}

maintenance_plan = {
    "code_change_required": True,
    "decision_reason": (
        "The calculation logic is incorrect."
    ),
    "affected_files": [
        {
            "file": "calculator.py",
            "functions": ["calculate_total"],
            "proposed_change": (
                "Multiply price by quantity."
            ),
            "reason": "Correct invoice calculation."
        }
    ]
}

plan_evaluation = {
    "decision": "APPROVE",
    "implementation_allowed": True,
    "evaluation_summary": (
        "The proposed modification addresses the identified defect."
    )
}

workspace_result = {
    "status": "created",
    "workspace_path": "isolated_workspace"
}

modification_result = {
    "status": "completed",
    "files_modified": [
        {
            "file": "calculator.py",
            "change_summary": (
                "Changed addition to multiplication."
            )
        }
    ]
}

repair_result = {
    "status": "success",
    "reason": "All tests passed.",
    "repair_attempts": 0,
    "test_history": [
        {
            "attempt": 1,
            "status": "passed",
            "failure_details": ""
        }
    ]
}


print("\nGenerating maintenance report...\n")

result = create_maintenance_report(
    email=email,
    category=category,
    project=project,
    codebase_investigation=codebase_investigation,
    maintenance_plan=maintenance_plan,
    plan_evaluation=plan_evaluation,
    workspace_result=workspace_result,
    modification_result=modification_result,
    repair_result=repair_result
)

report = result["report"]

print("========== MAINTENANCE REPORT ==========")

print("\nProject:", report["project"])

print("\nIssue:", report["issue_summary"])

print("\nRoot Cause:", report["root_cause"])

print("\nInvestigation Findings:")
for item in report["investigation_findings"]:
    print("-", item)

print("\nFiles Inspected:")
for item in report["files_inspected"]:
    print("-", item)

print("\nMaintenance Decision:")
print(report["maintenance_decision"])

print("\nPlan Evaluation:")
print(report["plan_evaluation"])

print("\nFiles Modified:")
for item in report["files_modified"]:
    print(item)

print("\nTest Results:")
for item in report["test_results"]:
    print("-", item)

print("\nRepair Attempts:")
print(report["repair_attempts"])

print("\nOutstanding Risks:")
for item in report["outstanding_risks"]:
    print("-", item)

print("\nHuman Intervention Required:")
print(report["human_intervention_required"])

print("\nHuman Intervention Reason:")
print(report["human_intervention_reason"])

print("\nFinal Status:")
print(report["final_status"])

print("\nFinal Summary:")
print(report["final_summary"])

print("\nReport Status:", result["status"])
