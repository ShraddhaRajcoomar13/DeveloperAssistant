
import shutil
import tempfile
import importlib.util

from pathlib import Path

from code_modification_agent import modify_project_code


def main():

    with tempfile.TemporaryDirectory() as temp_dir:

        root = Path(temp_dir)

        # 1. Create original project with a deliberate bug.
        original_project = root / "original_project"
        original_project.mkdir()

        source_code = """
def calculate_total(price, quantity):
    return price + quantity
"""

        original_file = original_project / "calculator.py"

        original_file.write_text(
            source_code,
            encoding="utf-8"
        )

        # 2. Create an isolated copy.
        workspace = root / "isolated_workspace"

        shutil.copytree(
            original_project,
            workspace
        )

        # 3. Define the approved maintenance plan.
        maintenance_plan = {
            "code_change_required": True,
            "decision_reason": (
                "The calculate_total function uses addition "
                "instead of multiplication."
            ),
            "affected_files": [
                {
                    "file": "calculator.py",
                    "functions": ["calculate_total"],
                    "proposed_change": (
                        "Change the function to return "
                        "price multiplied by quantity."
                    ),
                    "reason": (
                        "The current implementation calculates "
                        "the total incorrectly."
                    )
                }
            ],
            "implementation_steps": [
                "Correct the calculation in calculate_total."
            ]
        }

        evaluation = {
            "decision": "APPROVE",
            "implementation_allowed": True
        }

        # 4. Run the Code Modification Agent.
        print("\nGenerating and applying code modification...\n")

        result = modify_project_code(
            workspace_path=workspace,
            maintenance_plan=maintenance_plan,
            evaluation=evaluation
        )

        print("========== MODIFICATION RESULT ==========")

        print("Status:", result["status"])

        print("\nFiles Modified:")

        for item in result["files_modified"]:
            print(item)

        print("\nImplementation Notes:")

        for note in result["implementation_notes"]:
            print("-", note)

        # 5. Verify that the isolated file was modified.
        modified_file = workspace / "calculator.py"

        assert modified_file.exists()

        print("\nUpdated Source Code:")
        print(modified_file.read_text(encoding="utf-8"))

        # 6. Import and test the modified function.
        spec = importlib.util.spec_from_file_location(
            "modified_calculator",
            modified_file
        )

        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)

        actual = module.calculate_total(10, 3)

        print("\nFunction Test:")
        print("calculate_total(10, 3) =", actual)

        assert actual == 30, (
            f"Expected 30 but received {actual}"
        )

        # 7. Verify original project remains unchanged.
        original_content = original_file.read_text(
            encoding="utf-8"
        )

        assert original_content == source_code

        print("\nOriginal project remains unchanged.")

        assert result["status"] == "completed"

        print("\nALL TESTS PASSED")


if __name__ == "__main__":
    main()
