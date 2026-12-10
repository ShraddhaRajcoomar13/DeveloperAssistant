
import tempfile
from pathlib import Path

from repo_map import build_repo_map
from codebase_intelligence_agent import investigate_codebase


def create_sample_project(root):

    # Module 1: ETL execution
    (root / "supplier_etl.py").write_text(
        '''
from file_loader import load_supplier_file

def run_supplier_etl():
    """Run the supplier ETL process."""
    return load_supplier_file("supplier_data.csv")
''',
        encoding="utf-8"
    )

    # Module 2: File loading
    (root / "file_loader.py").write_text(
        '''
from pathlib import Path

def load_supplier_file(filename):
    """Load a supplier input file."""
    file_path = Path("input") / filename

    if not file_path.exists():
        raise FileNotFoundError(
            f"{filename} not found"
        )

    return file_path.read_text()
''',
        encoding="utf-8"
    )


def main():

    with tempfile.TemporaryDirectory() as temp_dir:

        project_path = Path(temp_dir)

        create_sample_project(project_path)

        # Generate map using the existing repo_map.py
        build_repo_map(
            root=str(project_path),
            output_file="REPO_MAP.md"
        )

        project = {
            "name": "Supplier_ETL",
            "location": str(project_path),
            "description": (
                "Processes supplier files and loads "
                "data into the database."
            )
        }

        email = """
        Subject: Supplier ETL Failure

        The supplier ETL process failed.
        The supplier input file was not found.
        Please investigate.
        """

        logs = [
            "05:00:01 INFO Starting supplier ETL",
            "05:00:02 INFO Calling run_supplier_etl",
            "05:00:03 ERROR FileNotFoundError",
            "05:00:03 ERROR supplier_data.csv not found"
        ]

        print("\nStarting recursive codebase investigation...\n")

        result = investigate_codebase(
            email=email,
            category="ETL_Job_Failure",
            project=project,
            logs=logs
        )

        print("\n========== INVESTIGATION ==========")

        print("Status:", result["status"])

        print("\nFiles inspected:")
        for file in result["files_inspected"]:
            print("-", file)

        print("\nDiscovery steps:", result["discovery_steps"])

        print("\nFindings:")
        print(result["investigation"])


if __name__ == "__main__":
    main()
