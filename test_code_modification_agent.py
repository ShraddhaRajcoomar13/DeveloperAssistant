
import tempfile
from pathlib import Path

from code_modification_agent import modify_project_code


def main():

    with tempfile.TemporaryDirectory() as temp_dir:

        workspace = Path(temp_dir) / "Supplier_ETL"
        workspace.mkdir()

        source_file = workspace / "supplier_etl.py"

        original_code = """
def run_supplier_etl():
    print("Running supplier ETL")
"""

        source_file.write_text(
            original_code,
            encoding="utf-8"
        )

        approved_evaluation = {
            "decision": "APPROVE",
            "implementation_allowed": True
        }

        print("\nTEST 1: No code change required")

        no_change_plan = {
            "code_change_required": False,
            "affected_files": []
        }

        result = modify_project_code(
            workspace,
            no_change_plan,
            approved_evaluation
        )

        print(result)

        assert result["status"] == "skipped"
        assert result["files_modified"] == []

        print("\nTEST 2: Unapproved plan is blocked")

        rejected_evaluation = {
            "decision": "REVISE",
            "implementation_allowed": False
        }

        change_plan = {
            "code_change_required": True,
            "affected_files": [
                {
                    "file": "supplier_etl.py",
                    "functions": ["run_supplier_etl"],
                    "proposed_change": "Improve error handling",
                    "reason": "Test scenario"
                }
            ]
        }

        try:
            modify_project_code(
                workspace,
                change_plan,
                rejected_evaluation
            )

            raise AssertionError(
                "Unapproved modification should be blocked."
            )

        except PermissionError as error:
            print("Correctly blocked:", error)

        print("\nTEST 3: Original workspace file remains unchanged")

        current_code = source_file.read_text(
            encoding="utf-8"
        )

        assert current_code == original_code

        print("Workspace file remains unchanged.")

        print("\nTEST 4: Code change plan without affected files")

        invalid_plan = {
            "code_change_required": True,
            "affected_files": []
        }

        try:
            modify_project_code(
                workspace,
                invalid_plan,
                approved_evaluation
            )

            raise AssertionError(
                "Plan without affected files should be rejected."
            )

        except ValueError as error:
            print("Correctly rejected:", error)

        print("\nALL TESTS PASSED")


if __name__ == "__main__":
    main()

