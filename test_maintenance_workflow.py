"""Manual end-to-end check of the full maintenance workflow.

Uses this repository as the target project, so the script is portable between
machines. It makes live OpenAI calls and writes isolated workspaces; run it
explicitly, never during test collection.
"""

from pathlib import Path

from maintenance_workflow import process_maintenance_email

BASE_DIR = Path(__file__).resolve().parent


def main():
    email = """
Subject: Supplier ETL job failure

The supplier ETL job failed because supplier_data.csv
could not be found in the expected input directory.

Please investigate and advise whether a code change is needed.
"""

    projects = {
        "Supplier_ETL": {
            "location": str(BASE_DIR),
            "description": (
                "Loads supplier CSV files and processes "
                "supplier data into the database."
            ),
        }
    }

    logs_by_project = {
        "Supplier_ETL": """
    2026-12-03 08:00:00 INFO Starting Supplier ETL job
    2026-12-03 08:00:01 INFO Checking input directory
    2026-12-03 08:00:02 ERROR FileNotFoundError:
    supplier_data.csv not found
    2026-12-03 08:00:03 ERROR ETL job terminated
    """
    }

    workspace_root = BASE_DIR.parent / "maintenance_workspaces"

    print("\nStarting complete maintenance workflow...\n")

    result = process_maintenance_email(
        approval_callback=lambda project, plan, evaluation: True,
        email=email,
        projects=projects,
        logs_by_project=logs_by_project,
        workspace_root=str(workspace_root),
    )

    print("\n========== WORKFLOW SUMMARY ==========")

    print("\nWorkflow Status:", result["status"])

    print("\nEmail Category:", result["email_category"])

    print("\nMatched Projects:")
    for project in result["matched_projects"]:
        print("-", project["name"])

    print("\nProject Results:")

    for project in result["project_results"]:

        print("\nProject:", project["project"])
        print("Status:", project["status"])

        if project["status"] == "completed":

            report = project["maintenance_report"]

            print("Root Cause:", report["root_cause"])
            print("Plan Evaluation:", report["plan_evaluation"])
            print("Final Maintenance Status:", report["final_status"])

            response = project["email_response"]

            print("\nEmail Draft:")
            print("Subject:", response["subject"])
            print(response["response"])

        else:
            print("Error:", project.get("error"))

    print("\nHuman Approval Required:", result["approval_required"])


if __name__ == "__main__":
    main()
