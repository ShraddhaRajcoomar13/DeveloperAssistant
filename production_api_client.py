"""Read-only client for the Production File Access API."""
import os
import requests


class ProductionAPIError(RuntimeError):
    """Raised when the production API is unreachable or returns an error."""

def _normalize_project_list(payload):
    """
    Normalize any reasonable /projects shape into a list of dicts.

    Handles:
      - [ {...}, {...} ]                         (list of projects)
      - {"projects": [ {...} ]}                  (wrapped list)
      - {"projects": {id: {...}}}                (wrapped map)
      - {"data": [...]}, {"items": [...]} ...    (other common wrappers)
      - {id: {...}}                              (direct map)
    """
    if payload is None:
        return []

    if isinstance(payload, list):
        items = payload
    elif isinstance(payload, dict):
        items = None
        for key in ("projects", "data", "items", "results"):
            inner = payload.get(key)
            if isinstance(inner, list):
                items = inner
                break
            if isinstance(inner, dict):
                items = list(inner.values())
                break
        if items is None:
            items = list(payload.values())
    else:
        return []

    out = []
    for item in items:
        if isinstance(item, dict):
            out.append(item)
        elif isinstance(item, list):
            out.extend(x for x in item if isinstance(x, dict))
    return out
    
    
class ProductionAPIClient:
    def __init__(self, base_url=None, api_key=None, timeout=30, session=None):
        self.base_url = (base_url or os.getenv("PRODUCTION_API_URL", "http://127.0.0.1:8800")).rstrip("/")
        self.api_key = api_key or os.getenv("PRODUCTION_API_KEY")
        if not self.api_key:
            raise ValueError("PRODUCTION_API_KEY is not set")
        self.timeout = timeout
        self.session = session or requests.Session()
        self.session.headers.update({
            "X-API-Key": self.api_key,
            "Accept": "application/json",
        })

    # -- transport ------------------------------------------------------
    def _get(self, path, params=None):
        url = f"{self.base_url}{path}"
        try:
            r = self.session.get(url, params=params, timeout=self.timeout)
        except requests.RequestException as e:
            raise ProductionAPIError(f"GET {url} failed: {e}") from e
        if r.status_code >= 400:
            raise ProductionAPIError(f"GET {url} -> {r.status_code}: {r.text[:500]}")
        try:
            return r.json()
        except ValueError as e:
            raise ProductionAPIError(f"GET {url} returned non-JSON body") from e

    # -- discovery ------------------------------------------------------
    def health(self):
        return self._get("/health")

    def whoami(self):
        return self._get("/whoami")
        
    def get_projects_raw(self):
        """Return the raw /projects payload (dict or list — shape varies by server)."""
        return self._get("/projects")

    def get_projects(self):
        """Return the /projects payload normalized to a list of project dicts."""
        return _normalize_project_list(self.get_projects_raw())

    def get_summary(self, project_id):
        return self._get(f"/projects/{project_id}/summary")

    def get_files(self, project_id, **params):
        return self._get(f"/projects/{project_id}/files", params=params or None)

    # -- source retrieval ----------------------------------------------
    def get_file(self, project_id, path, start_line=None, end_line=None):
        params = {"path": path}
        if start_line is not None:
            params["start_line"] = start_line
        if end_line is not None:
            params["end_line"] = end_line
        return self._get(f"/projects/{project_id}/file", params=params)

    def get_file_text(self, project_id, path, max_bytes=200_000):
        """Follow `next_start_line` until the file is fully retrieved."""
        parts, start_line, total = [], 1, 0
        while True:
            result = self.get_file(project_id, path, start_line=start_line)
            content = result.get("content", "")
            parts.append(content)
            total += len(content)
            if total > max_bytes:
                raise ProductionAPIError(
                    f"File {path} exceeded {max_bytes} bytes; refusing to truncate silently."
                )
            if not result.get("truncated"):
                break
            next_line = result.get("next_start_line")
            if not next_line or next_line <= start_line:
                raise ProductionAPIError(f"Invalid pagination response for {path}")
            start_line = next_line
        return "\n".join(parts)

    # -- operational data ----------------------------------------------
    def get_logs(self, project_id, source=None, limit=1000, since_minutes=1440, min_level=None):
        params = {"limit": min(limit, 10_000), "since_minutes": since_minutes}
        if source:
            params["source"] = source
        if min_level:
            params["min_level"] = min_level
        return self._get(f"/projects/{project_id}/logs", params=params)

    def get_errors(self, project_id, source=None, since_hours=24, limit=100):
        params = {"since_hours": since_hours, "limit": min(limit, 500)}
        if source:
            params["source"] = source
        return self._get(f"/projects/{project_id}/errors", params=params)

    def get_dependencies(self, project_id):
        return self._get(f"/projects/{project_id}/dependencies")

    def close(self):
        self.session.close()

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()