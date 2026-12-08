"""Uniform read access to a project, local or remote."""
import logging
from pathlib import Path

from production_api_client import ProductionAPIError

logger = logging.getLogger(__name__)

REPO_MAP_FILENAME = "REPO_MAP.md"
MAX_REPO_MAP_BYTES = 2_000_000


def _find_repository_map(files):
    """Return the listed path of the root REPO_MAP.md, if the project has one."""
    def normalised(file_entry):
        path = str(file_entry.get("path") or "").replace("\\", "/").strip()
        while path.startswith("./"):
            path = path[2:]
        return path.lstrip("/")

    for file_entry in files:
        if normalised(file_entry) == REPO_MAP_FILENAME:
            return file_entry.get("path")

    for file_entry in files:
        if normalised(file_entry).lower() == REPO_MAP_FILENAME.lower():
            return file_entry.get("path")

    return None


class ProjectAccessError(RuntimeError):
    pass


class LocalProjectAccess:
    kind = "local"

    def __init__(self, location):
        self.location = Path(location).resolve()

    def read_repository_map(self):
        p = self.location / "REPO_MAP.md"
        if not p.exists():
            raise ProjectAccessError(f"REPO_MAP.md not found in {self.location}")
        return p.read_text(encoding="utf-8")

    def read_source_file(self, relative_path, max_bytes=None):
        target = (self.location / relative_path).resolve()
        try:
            target.relative_to(self.location)
        except ValueError:
            raise ProjectAccessError(f"path escapes project: {relative_path}")
        if not target.is_file():
            raise ProjectAccessError(f"not a file: {relative_path}")
        if max_bytes is not None and target.stat().st_size > max_bytes:
            raise ProjectAccessError(
                f"{relative_path} exceeded {max_bytes} bytes; refusing to truncate silently."
            )
        return target.read_text(encoding="utf-8")


class RemoteProjectAccess:
    kind = "remote"

    def __init__(self, api, project_id, summary=None):
        self.api = api
        self.project_id = project_id
        self._summary = summary

    def summary(self):
        if self._summary is None:
            self._summary = self.api.get_summary(self.project_id)
        return self._summary

    def list_source_files(self):
        """Returns the raw /files payload so callers can honour truncation flags."""
        return self.api.get_files(self.project_id)

    def read_repository_map(self):
        """Prefer the project's own REPO_MAP.md; synthesise one if it is absent.

        Remote projects may ship the same generated REPO_MAP.md as local ones,
        which carries the module directory, symbol index and call graph the
        investigation prompt relies on. Only fall back to a summary/file-list
        synthesis when no such file exists or it cannot be read.
        """
        files = self.list_source_files().get("files", [])
        map_path = _find_repository_map(files)

        if map_path is not None:
            try:
                return self.api.get_file_text(
                    self.project_id,
                    map_path,
                    max_bytes=MAX_REPO_MAP_BYTES,
                )
            except (ProductionAPIError, OSError) as exc:
                logger.warning(
                    "Could not read %s for project %s (%s); synthesising a map instead.",
                    map_path,
                    self.project_id,
                    exc,
                )

        return self._synthesize_repository_map(files)

    def _synthesize_repository_map(self, files):
        """Build a best-effort map from /summary + /files."""
        s = self.summary()
        lines = [
            "# Generated Repository Map",
            "",
            "> No REPO_MAP.md was available for this remote project. This map was",
            "> generated from the API's project summary and file listing, so it has",
            "> no symbol index or call-graph sections; inspect source files directly.",
            "",
            f"## Project: {s.get('name', self.project_id)}",
            "",
        ]
        if s.get("description"):
            lines += [s["description"], ""]
        if s.get("entry_points"):
            lines += ["## Entry Points"] + [f"- {e}" for e in s["entry_points"]] + [""]
        if s.get("structure"):
            lines += ["## Structure", "```", str(s["structure"]), "```", ""]
        lines += ["## Files"]
        for f in files:
            lines.append(f"- `{f.get('path')}` ({f.get('language', 'unknown')})")
        return "\n".join(lines)

    def read_source_file(self, relative_path, max_bytes=None):
        return self.api.get_file_text(self.project_id, relative_path, max_bytes=max_bytes if max_bytes is not None else 200_000)