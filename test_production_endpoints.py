"""Manual endpoint explorer.

Run directly to dump every endpoint for one project:

    python test_production_endpoints.py [project_id]

Not collected by pytest: this script performs live API calls, so importing it
during collection must not require credentials or a running production API.
"""
import sys
from pprint import pprint

from production_api_client import ProductionAPIClient


DEFAULT_PROJECT_ID = "sttt"


def main():
    client = ProductionAPIClient()

    project_id = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_PROJECT_ID

    print("\n=== PROJECTS ===")
    pprint(client.get_projects())

    print("\n=== PROJECT SUMMARY ===")
    pprint(client.get_summary(project_id))

    print("\n=== SOURCE FILES ===")
    pprint(client.get_files(project_id))

    print("\n=== LOGS ===")
    pprint(client.get_logs(project_id, source="app", limit=20))

    print("\n=== ERRORS ===")
    pprint(client.get_errors(project_id, source="app", limit=20))

    print("\n=== DEPENDENCIES ===")
    pprint(client.get_dependencies(project_id))


if __name__ == "__main__":
    main()
