
import tempfile
import shutil
import subprocess
import sys

from pathlib import Path

from repair_orchestrator import run_repair_cycle


def main():

    with tempfile.TemporaryDirectory() as temp_dir:

        root = Path(temp_dir)

        # 1. Create project with deliberate bug.
        original_project = root / "original_project"
        original_project.mkdir()

        (original_project / "calculator.py").write_text(
            """
def calculate_total(price, quantity):
    return price + quantity
""",
            encoding="utf-8"
        )

        (original_project / "test_calculator.py").write_text(
            """
from calculator import calculate_total

def test_calculate_total():
    assert calculate_total(10, 3) == 30
""",
            encoding="utf-8"
        )

        # 2. Create isolated workspace.
        workspace = root / "isolated_workspace"

        shutil.copytree(
            original_project,
            workspace
        )

        # 3. Approved maintenance plan.
        maintenance_plan = {
            "code_change_required": True,
            "decision_reason": (
                "The function incorrectly adds price and quantity."
            ),
            "affected_files": [
                {
                    "file": "calculator.py",
                    "functions": ["calculate_total"],
                    "proposed_change": (
                        "Multiply price by quantity instead of adding."
                    ),
                    "reason": (
                        "The current calculation produces an incorrect total."
                    )
                }
            ],
            "implementation_steps": [
                "Correct calculate_total to multiply price and quantity."
            ]
        }

        evaluation = {
            "decision": "APPROVE",
            "implementation_allowed": True
        }

        # 4. Run complete repair cycle.
        print("\nStarting automated repair cycle...\n")

        result = run_repair_cycle(
            workspace_path=workspace,
            maintenance_plan=maintenance_plan,
            evaluation=evaluation
        )

        print("\n========== REPAIR CYCLE RESULT ==========")

        print("Status:", result["status"])
        print("Reason:", result["reason"])
        print("Repair attempts:", result["repair_attempts"])

        print("\nTest History:")

        for item in result["test_history"]:
            print(
                f"Attempt {item['attempt']}: {item['status']}"
            )

        # 5. Verify final function.
        print("\n========== FINAL VERIFICATION ==========")

        verification = subprocess.run(
            [
                sys.executable,
                "-c",
                (
                    "from calculator import calculate_total; "
                    "assert calculate_total(10, 3) == 30; "
                    "print('Calculation verified: 30')"
                )
            ],
            cwd=str(workspace),
            capture_output=True,
            text=True
        )

        print(verification.stdout)
        print(verification.stderr)

        assert verification.returncode == 0
        assert result["status"] == "success"

        # 6. Verify original project remains unchanged.
        original_code = (
            original_project / "calculator.py"
        ).read_text(encoding="utf-8")

        assert "return price + quantity" in original_code

        print("Original project remains unchanged.")

        print("\nALL TESTS PASSED")


if __name__ == "__main__":
    main()
