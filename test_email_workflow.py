
from email_workflow import process_email


# ---------------------------------------
# Sample project registry
# ---------------------------------------

projects = {
    "Supplier_ETL": {
        "location": r"C:\Projects\Supplier_ETL",
        "description": (
            "Processes supplier files and loads "
            "data into the database."
        )
    },
    "Finance_Dashboard": {
        "location": r"C:\Projects\Finance_Dashboard",
        "description": (
            "Displays financial reports, revenue "
            "and expense analytics."
        )
    },
    "Customer_API": {
        "location": r"C:\Projects\Customer_API",
        "description": (
            "Provides customer data through REST APIs."
        )
    }
}


# ---------------------------------------
# Simulated incoming email
# ---------------------------------------

email = """
Subject: Supplier ETL Job Failed

The supplier ETL job failed during the latest run.
The expected supplier input file was not processed.

Please investigate the cause and advise.
"""


# ---------------------------------------
# Simulated project logs
# ---------------------------------------

logs_by_project = {
    "Supplier_ETL": [
        "2026-12-03 05:00:01 INFO Starting Supplier ETL job",
        "2026-12-03 05:00:02 INFO Checking input directory",
        "2026-12-03 05:00:03 ERROR FileNotFoundError: supplier_data.csv not found",
        "2026-12-03 05:00:03 ERROR ETL job terminated"
    ]
}


# ---------------------------------------
# Run complete workflow
# ---------------------------------------

print("\nStarting email workflow...\n")

result = process_email(
    email=email,
    projects=projects,
    logs_by_project=logs_by_project
)


# ---------------------------------------
# Display results
# ---------------------------------------

print("\n========== WORKFLOW RESULTS ==========")

print("\nStatus:", result["status"])
print("Category:", result["category"])

print("\nMatched Projects:")
for project in result.get("matched_projects", []):
    print("-", project["name"])

print("\nInvestigation:")
for item in result.get("investigations", []):
    print("\nProject:", item["project"])
    for key, value in item["investigation"].items():
        print(f"{key}: {value}")

print("\n========== EMAIL DRAFT ==========")

draft = result.get("email_response", {})

print("Subject:", draft.get("subject"))
print("\n", draft.get("response"))

print("\nApproval Required:", result.get("approval_required"))
