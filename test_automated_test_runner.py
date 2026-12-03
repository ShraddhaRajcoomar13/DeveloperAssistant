
import tempfile
from pathlib import Path

from automated_test_runner import run_tests


def create_test_file(workspace, content):

    test_file = workspace / "test_sample.py"

    test_file.write_text(
        content,
        encoding="utf-8"
    )


def main():

    with tempfile.TemporaryDirectory() as temp_dir:

        root = Path(temp_dir)

        # TEST 1: Successful test
        print("\nTEST 1: Successful test")

        passing_workspace = root / "passing"
        passing_workspace.mkdir()

        create_test_file(
            passing_workspace,
            """
def test_addition():
    assert 2 + 2 == 4
"""
        )

        result = run_tests(passing_workspace)

        print("Status:", result["status"])
        print("Output:", result["stdout"])

        assert result["status"] == "passed"

        # TEST 2: Failed test
        print("\nTEST 2: Failed test")

        failing_workspace = root / "failing"
        failing_workspace.mkdir()

        create_test_file(
            failing_workspace,
            """
def test_addition():
    assert 2 + 2 == 5
"""
        )

        result = run_tests(failing_workspace)

        print("Status:", result["status"])
        print("Failure details:")
        print(result["failure_details"])

        assert result["status"] == "failed"
        assert result["failure_details"]

        # TEST 3: Timeout
        print("\nTEST 3: Timeout")

        timeout_workspace = root / "timeout"
        timeout_workspace.mkdir()

        create_test_file(
            timeout_workspace,
            """
import time

def test_slow():
    time.sleep(5)
"""
        )

        result = run_tests(
            timeout_workspace,
            timeout_seconds=1
        )

        print("Status:", result["status"])
        print("Failure details:", result["failure_details"])

        assert result["status"] == "timeout"

        # TEST 4: Invalid attempt number
        print("\nTEST 4: Invalid attempt number")

        try:
            run_tests(
                passing_workspace,
                attempt=5
            )

            raise AssertionError(
                "Invalid attempt should have been rejected."
            )

        except ValueError as error:
            print("Correctly rejected:", error)

        print("\nALL TESTS PASSED")


if __name__ == "__main__":
    main()
