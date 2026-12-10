
import tempfile
from pathlib import Path

from isolated_workspace_manager import create_isolated_workspace


def main():

    with tempfile.TemporaryDirectory() as temp_dir:

        root = Path(temp_dir)

        # Create a sample project.
        project_path = root / "Supplier_ETL"
        project_path.mkdir()

        source_file = project_path / "supplier_etl.py"
        source_file.write_text(
            "print('Original project')",
            encoding="utf-8"
        )

        workspace_root = root / "isolated_workspaces"

        approved_evaluation = {
            "decision": "APPROVE",
            "implementation_allowed": True
        }

        print("\nTEST 1: No code change required")

        no_change_plan = {
            "code_change_required": False
        }

        result = create_isolated_workspace(
            project_path,
            workspace_root,
            no_change_plan,
            approved_evaluation
        )

        print(result)

        assert result["status"] == "skipped"
        assert not workspace_root.exists()

        print("\nTEST 2: Approved code change required")

        change_plan = {
            "code_change_required": True
        }

        result = create_isolated_workspace(
            project_path,
            workspace_root,
            change_plan,
            approved_evaluation
        )

        print(result)

        assert result["status"] == "created"

        copied_file = (
            Path(result["workspace_path"]) / "supplier_etl.py"
        )

        assert copied_file.exists()

        print("\nTEST 3: Original project remains unchanged")

        assert source_file.read_text(
            encoding="utf-8"
        ) == "print('Original project')"

        print("Original project is intact.")

        print("\nTEST 4: Unapproved plan is blocked")

        rejected_evaluation = {
            "decision": "REVISE",
            "implementation_allowed": False
        }

        try:
            create_isolated_workspace(
                project_path,
                root / "blocked_workspace",
                change_plan,
                rejected_evaluation
            )

            raise AssertionError(
                "Unapproved plan should have been blocked."
            )

        except PermissionError as error:
            print("Correctly blocked:", error)

        print("\nALL TESTS PASSED")


if __name__ == "__main__":
    main()
