
from log_investigation_agent import investigate_issue


email = """
Subject: Supplier ETL Job Failed

The supplier ETL job failed during the latest run.
The expected supplier input file was not processed.
Please investigate the cause.
"""

category = "ETL_Job_Failure"

project = {
    "name": "Supplier_ETL",
    "description": "Processes supplier files and loads data into the database."
}

logs = [
    "2026-12-03 05:00:01 INFO Starting Supplier ETL job",
    "2026-12-03 05:00:02 INFO Checking input directory",
    "2026-12-03 05:00:03 ERROR FileNotFoundError: supplier_data.csv not found",
    "2026-12-03 05:00:03 ERROR ETL job terminated",
]


print("Investigating ETL failure...\n")

result = investigate_issue(
    email=email,
    category=category,
    project=project,
    logs=logs
)

print("========== INVESTIGATION RESULTS ==========")

for key, value in result.items():
    print(f"\n{key}: {value}")
