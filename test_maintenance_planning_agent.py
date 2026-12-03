
from maintenance_planning_agent import create_maintenance_plan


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

result = create_maintenance_plan(
    email=email,
    category=category,
    project=project,
    investigation=investigation
)

plan = result["maintenance_plan"]

print("========== MAINTENANCE PLAN ==========")

print("\nProject:", result["project"])

print("\nCode Change Required:")
print(plan["code_change_required"])

print("\nDecision Reason:")
print(plan["decision_reason"])

print("\nAffected Files:")
for item in plan["affected_files"]:
    print(item)

print("\nImplementation Steps:")
for step in plan["implementation_steps"]:
    print("-", step)

print("\nTesting Strategy:")
for test in plan["testing_strategy"]:
    print("-", test)

print("\nRisks:")
for risk in plan["risks"]:
    print("-", risk)

print("\nAdditional Investigation:")
for item in plan["additional_investigation"]:
    print("-", item)
