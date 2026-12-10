"""Manual API smoke check.

Run directly:

    python test_production_api.py

Not collected by pytest: this script performs live API calls, so importing it
during collection must not require credentials or a running production API.
"""
from production_api_client import ProductionAPIClient


def main():
    api = ProductionAPIClient()

    print("Health:")
    print(api.health())

    print("\nAPI identity:")
    print(api.whoami())

    print("\nAvailable projects:")
    for project in api.get_projects():
        print(project)


if __name__ == "__main__":
    main()
