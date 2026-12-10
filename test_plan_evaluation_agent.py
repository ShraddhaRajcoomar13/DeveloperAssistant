
from maintenance_planning_agent import create_maintenance_plan
from plan_evaluation_agent import evaluate_maintenance_plan


email = """
Subject: Supplier ETL Job Failed

The supplier ETL job failed because the expected
supplier input file was not processed.
Please investigate.
"""

category = "ETL_Job_Failure"

project = {
    "name": "Supplier_ETL",
    "location": r"C:\Projects\Supplier_ETL",
    "description": "Processes supplier files and loads data into the database."
}

investigation = {
    "issue_summary": (
        "The Supplier ETL job failed because "
        "supplier_data.csv was not found."
    ),
    "findings": [
        "The ETL job started successfully.",
        "The input directory was checked.",
        "FileNotFoundError was raised.",
        "The job terminated immediately afterwards."
    ],
    "likely_root_cause": (
        "The supplier input file was missing "
        "from the expected input directory."
    ),
    "code_changes_required": False,
    "confidence": "high",
    "recommended_next_step": (
        "Verify upstream supplier file delivery."
    )
}


print("\nCreating maintenance plan...\n")

plan_result = create_maintenance_plan(
    email=email,
    category=category,
    project=project,
    investigation=investigation
)

maintenance_plan = plan_result["maintenance_plan"]

print("Maintenance plan created.")

print("\nEvaluating maintenance plan independently...\n")

evaluation_result = evaluate_maintenance_plan(
    email=email,
    category=category,
    project=project,
    investigation=investigation,
    maintenance_plan=maintenance_plan
)

evaluation = evaluation_result["evaluation"]

print("========== PLAN EVALUATION ==========")

print("\nProject:", evaluation_result["project"])

print("\nDecision:")
print(evaluation["decision"])

print("\nEvaluation Summary:")
print(evaluation["evaluation_summary"])

print("\nStrengths:")
for item in evaluation["strengths"]:
    print("-", item)

print("\nIssues:")
for item in evaluation["issues"]:
    print("-", item)

print("\nRequired Changes:")
for item in evaluation["required_changes"]:
    print("-", item)

print("\nSafety Assessment:")
print(evaluation["safety_assessment"])

print("\nImplementation Allowed:")
print(evaluation["implementation_allowed"])

print("\nStatus:", evaluation_result["status"])
