
import subprocess
import sys

from pathlib import Path


MAX_REPAIR_ATTEMPTS = 3
DEFAULT_TIMEOUT = 300


def run_tests(
    workspace_path,
    attempt=1,
    timeout_seconds=DEFAULT_TIMEOUT
):

    workspace = Path(workspace_path).resolve()

    if not workspace.exists() or not workspace.is_dir():
        raise FileNotFoundError(
            f"Workspace does not exist: {workspace}"
        )

    if attempt < 1 or attempt > MAX_REPAIR_ATTEMPTS + 1:
        raise ValueError(
            f"Invalid test attempt. Maximum allowed: "
            f"{MAX_REPAIR_ATTEMPTS + 1}"
        )

    if timeout_seconds <= 0:
        raise ValueError("Timeout must be greater than zero.")

    command = [
        sys.executable,
        "-m",
        "pytest",
        "-q"
    ]

    print(f"\nRunning tests: Attempt {attempt}")
    print(f"Workspace: {workspace}")

    try:

        process = subprocess.run(
            command,
            cwd=str(workspace),
            capture_output=True,
            text=True,
            timeout=timeout_seconds,
            shell=False
        )

        passed = process.returncode == 0

        return {
            "status": "passed" if passed else "failed",
            "attempt": attempt,
            "return_code": process.returncode,
            "stdout": process.stdout,
            "stderr": process.stderr,
            "failure_details": (
                process.stdout + "\n" + process.stderr
                if not passed else ""
            ),
            "repair_attempts_remaining": max(
                0, MAX_REPAIR_ATTEMPTS - (attempt - 1)
            ),
            "workspace_path": str(workspace)
        }

    except subprocess.TimeoutExpired as error:

        return {
            "status": "timeout",
            "attempt": attempt,
            "return_code": None,
            "stdout": error.stdout or "",
            "stderr": error.stderr or "",
            "failure_details": (
                f"Tests exceeded the {timeout_seconds}-second timeout."
            ),
            "repair_attempts_remaining": max(
                0, MAX_REPAIR_ATTEMPTS - (attempt - 1)
            ),
            "workspace_path": str(workspace)
        }

    except Exception as error:

        return {
            "status": "error",
            "attempt": attempt,
            "return_code": None,
            "stdout": "",
            "stderr": str(error),
            "failure_details": str(error),
            "repair_attempts_remaining": max(
                0, MAX_REPAIR_ATTEMPTS - (attempt - 1)
            ),
            "workspace_path": str(workspace)
        }
