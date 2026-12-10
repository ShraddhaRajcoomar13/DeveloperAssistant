
from project_matching_agent import match_projects


projects = {
    "Supplier_ETL": {
        "location": "C:/Projects/Supplier_ETL",
        "description": "Processes supplier files and loads data into the database."
    },
    "Finance_Dashboard": {
        "location": "C:/Projects/Finance_Dashboard",
        "description": "Displays financial reports, revenue and expense analytics."
    },
    "Customer_API": {
        "location": "C:/Projects/Customer_API",
        "description": "Provides customer data through REST APIs and database queries."
    }
}


test_emails = [
    {
        "name": "Single project match",
        "email": """
        Subject: Supplier ETL failure

        The supplier file failed to load into the database.
        Please investigate the overnight ETL process.
        """
    },
    {
        "name": "Multiple project match",
        "email": """
        Subject: Customer financial reporting issue

        Customer revenue data is not appearing correctly
        in the finance dashboard. Please investigate
        the customer API and reporting integration.
        """
    }
]


for test in test_emails:

    print("\n" + "=" * 60)
    print("TEST:", test["name"])
    print("=" * 60)

    result = match_projects(
        email=test["email"],
        projects=projects
    )

    print("\nStatus:", result["status"])

    print("\nMatched projects:")

    for project in result["matched_projects"]:
        print("\nProject:", project["name"])
        print("Reason:", project["reason"])
