
import hashlib
import json
import os
import shutil
import stat
from datetime import datetime, timezone
from pathlib import Path


EXCLUDED_DIRECTORIES = {
    ".git",
    ".venv",
    "venv",
    "env",
    "__pycache__",
    "node_modules",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
    ".cache",
    ".tox",
    "dist",
    "build",
    "secrets",
    "credentials",
    ".ssh",
}

EXCLUDED_FILES = {
    ".env",
    "id_rsa",
    "id_ed25519",
    "id_ecdsa",
    "id_dsa",
    "credentials",
    "credentials.json",
    "secrets.json",
}

EXCLUDED_EXTENSIONS = {
    ".pem",
    ".key",
    ".p12",
    ".pfx",
    ".crt",
    ".cer",
    ".der",
    ".jks",
    ".kdb",
}

EXCLUDED_NAME_PARTS = {
    "private_key",
    "private-key",
    "secret",
    "credential",
    "password",
    "apikey",
    "api_key",
    "access_token",
}

MANIFEST_NAME = "MAINTENANCE_WORKSPACE_MANIFEST.json"


def is_within_directory(path, directory):
    """Return True if path is inside directory or equals it."""

    try:
        Path(path).resolve().relative_to(Path(directory).resolve())
        return True
    except ValueError:
        return False


def is_sensitive_file(filename):
    """Identify files that should never enter an isolated workspace."""

    name = filename.lower()
    path = Path(name)

    if name in EXCLUDED_FILES:
        return True

    if name.startswith(".env"):
        return True

    if path.suffix in EXCLUDED_EXTENSIONS:
        return True

    if any(part in name for part in EXCLUDED_NAME_PARTS):
        return True

    return False


def calculate_sha256(file_path):
    """Calculate a SHA-256 hash for audit purposes."""

    digest = hashlib.sha256()

    with open(file_path, "rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(chunk)

    return digest.hexdigest()


def create_isolated_workspace(
    project_path,
    workspace_root,
    maintenance_plan,
    evaluation
):
    """
    Create a secure, isolated copy of a project.

    Security controls:
    - Requires explicit plan evaluator approval.
    - Requires code changes to be necessary.
    - Excludes secrets and credentials.
    - Excludes dependencies, caches and generated directories.
    - Does not copy symbolic links.
    - Prevents source/workspace path overlap.
    - Refuses to overwrite existing workspaces.
    - Creates a manifest containing copied file hashes.
    """

    raw_source = Path(project_path).expanduser()
    raw_workspace_root = Path(workspace_root).expanduser()

    # --------------------------------------------------
    # 1. Validate the source and workspace paths
    # --------------------------------------------------

    if raw_source.is_symlink():
        raise PermissionError(
            "Workspace creation blocked: source directory "
            "cannot be a symbolic link."
        )

    if raw_workspace_root.exists() and raw_workspace_root.is_symlink():
        raise PermissionError(
            "Workspace creation blocked: workspace root "
            "cannot be a symbolic link."
        )

    source = raw_source.resolve()
    workspace_root = raw_workspace_root.resolve()

    if not source.exists() or not source.is_dir():
        raise FileNotFoundError(
            f"Project directory does not exist: {source}"
        )

    # --------------------------------------------------
    # 2. Require independent plan approval
    # --------------------------------------------------

    if not isinstance(evaluation, dict):
        raise TypeError("Evaluation must be a dictionary.")

    if evaluation.get("decision") != "APPROVE":
        raise PermissionError(
            "Workspace creation blocked: plan not approved."
        )

    if evaluation.get("implementation_allowed") is not True:
        raise PermissionError(
            "Workspace creation blocked: implementation "
            "not explicitly allowed."
        )

    # --------------------------------------------------
    # 3. Skip if no code change is required
    # --------------------------------------------------

    if maintenance_plan.get("code_change_required") is not True:
        return {
            "status": "skipped",
            "reason": "The approved plan does not require code changes.",
            "source_path": str(source),
            "workspace_path": None
        }

    # --------------------------------------------------
    # 4. Prevent unsafe source/workspace overlap
    # --------------------------------------------------

    if workspace_root == source or is_within_directory(
        workspace_root, source
    ):
        raise ValueError(
            "Workspace root cannot be inside the source project."
        )

    destination = workspace_root / source.name

    resolved_destination = destination.resolve()

    if resolved_destination == source:
        raise ValueError(
            "Workspace destination resolves to the original project."
        )

    if is_within_directory(resolved_destination, source):
        raise ValueError(
            "Workspace destination cannot be inside the source project."
        )

    if is_within_directory(source, resolved_destination):
        raise ValueError(
            "Workspace destination cannot contain the source project."
        )

    # --------------------------------------------------
    # 5. Prevent overwriting an existing workspace
    # --------------------------------------------------

    if destination.exists():
        raise FileExistsError(
            f"Workspace already exists: {destination}"
        )

    manifest_path = workspace_root / (
        f"{source.name}_{MANIFEST_NAME}"
    )

    if manifest_path.exists():
        raise FileExistsError(
            f"Workspace manifest already exists: {manifest_path}"
        )

    workspace_root.mkdir(parents=True, exist_ok=True)

    # --------------------------------------------------
    # 6. Copy files selectively and safely
    # --------------------------------------------------

    copied_files = []
    excluded_items = []

    try:
        destination.mkdir(parents=False, exist_ok=False)

        for current_root, directories, filenames in os.walk(
            source,
            topdown=True,
            followlinks=False
        ):
            current_path = Path(current_root)

            # Confirm that the current directory remains
            # inside the original project.
            if not is_within_directory(current_path, source):
                directories[:] = []
                continue

            # Remove excluded and symbolic-link directories.
            safe_directories = []

            for directory_name in directories:
                directory_path = current_path / directory_name
                relative_path = directory_path.relative_to(source)

                if directory_name.lower() in EXCLUDED_DIRECTORIES:
                    excluded_items.append({
                        "path": str(relative_path),
                        "reason": "excluded_directory"
                    })
                    continue

                if directory_path.is_symlink():
                    excluded_items.append({
                        "path": str(relative_path),
                        "reason": "symbolic_link"
                    })
                    continue

                if not directory_path.is_dir():
                    excluded_items.append({
                        "path": str(relative_path),
                        "reason": "not_a_directory"
                    })
                    continue

                safe_directories.append(directory_name)

            directories[:] = safe_directories

            # Create the corresponding destination directory.
            relative_directory = current_path.relative_to(source)
            target_directory = destination / relative_directory

            target_directory.mkdir(parents=True, exist_ok=True)

            # Copy eligible regular files.
            for filename in filenames:
                source_file = current_path / filename
                relative_file = source_file.relative_to(source)

                if is_sensitive_file(filename):
                    excluded_items.append({
                        "path": str(relative_file),
                        "reason": "sensitive_file"
                    })
                    continue

                if source_file.is_symlink():
                    excluded_items.append({
                        "path": str(relative_file),
                        "reason": "symbolic_link"
                    })
                    continue

                try:
                    file_mode = source_file.stat().st_mode

                    if not stat.S_ISREG(file_mode):
                        excluded_items.append({
                            "path": str(relative_file),
                            "reason": "not_a_regular_file"
                        })
                        continue

                    resolved_file = source_file.resolve(strict=True)

                    if not is_within_directory(resolved_file, source):
                        excluded_items.append({
                            "path": str(relative_file),
                            "reason": "path_outside_source"
                        })
                        continue

                    target_file = destination / relative_file
                    target_file.parent.mkdir(
                        parents=True,
                        exist_ok=True
                    )

                    shutil.copy2(source_file, target_file)

                    if target_file.suffix.lower() in {".xlsx", ".xlsm"}:
                        try:
                            from excel_sandbox import (
                                strip_external_connections, verify_unconnected)
                            strip_external_connections(target_file)
                            _ok, _issues = verify_unconnected(target_file)
                            if not _ok:
                                raise RuntimeError(
                                    f"Excel sandbox incomplete for {relative_file}: {_issues}")
                        except ImportError:
                            pass
                        except Exception as _exc:
                            raise RuntimeError(
                                f"Excel sandboxing failed for {relative_file}: {_exc}") from _exc

                    copied_files.append({
                        "path": str(relative_file),
                        "sha256": calculate_sha256(target_file),
                        "size_bytes": target_file.stat().st_size
                    })

                except OSError as error:
                    raise RuntimeError(
                        f"Failed to copy project file "
                        f"{relative_file}: {error}"
                    ) from error

        # --------------------------------------------------
        # 7. Create an audit manifest
        # --------------------------------------------------

        manifest = {
            "created_at": datetime.now(
                timezone.utc
            ).isoformat(),

            "source_path": str(source),
            "workspace_path": str(destination),

            "security_controls": {
                "secrets_excluded": True,
                "symbolic_links_excluded": True,
                "dependencies_excluded": True,
                "generated_directories_excluded": True,
                "original_source_modified": False
            },

            "files_copied": copied_files,
            "files_excluded": excluded_items,

            "total_files_copied": len(copied_files),
            "total_items_excluded": len(excluded_items)
        }

        with open(
            manifest_path,
            "w",
            encoding="utf-8"
        ) as manifest_file:
            json.dump(
                manifest,
                manifest_file,
                indent=4
            )

        return {
            "status": "created",
            "reason": "Secure isolated project copy created successfully.",
            "source_path": str(source),
            "workspace_path": str(destination),
            "manifest_path": str(manifest_path),
            "files_copied": len(copied_files),
            "files_excluded": len(excluded_items)
        }

    except Exception:
        # Remove incomplete workspace if creation fails.
        if destination.exists():
            shutil.rmtree(destination)

        if manifest_path.exists():
            manifest_path.unlink()

        raise
