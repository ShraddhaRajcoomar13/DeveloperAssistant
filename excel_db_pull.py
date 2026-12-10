"""Read-only MSSQL query tool for the Excel maintenance pipeline.

Safety model:
  * Connections come from excel_db_config.json (never from a workbook)
  * Only SELECT / WITH...AS...SELECT are allowed
  * No INSERT/UPDATE/DELETE/DROP/EXEC/MERGE/INTO
  * No multi-statement SQL
  * Parameterised only — caller must use ? placeholders + params list
  * Row cap enforced (default 5000, hard ceiling 50000)
  * Every query logged to excel_db_audit.log

The tool is read-only by design. Combined with a db_datareader-only MSSQL
account, writes are impossible at the database layer too.
"""
from __future__ import annotations
import json
import os
import re
from datetime import datetime, date, timezone
from decimal import Decimal
from pathlib import Path
from typing import Any

try:
    import pyodbc
    HAS_PYODBC = True
except ImportError:
    pyodbc = None  # type: ignore
    HAS_PYODBC = False


CONFIG_PATH = Path(os.getenv("EXCEL_DB_CONFIG", "excel_db_config.json"))
AUDIT_PATH = Path(os.getenv("EXCEL_DB_AUDIT", "excel_db_audit.log"))
DEFAULT_MAX_ROWS = 5000
HARD_MAX_ROWS = 50000


class DbPullError(RuntimeError):
    pass


# ---------------------------------------------------------------------------
# Read-only SQL enforcement
# ---------------------------------------------------------------------------

_FORBIDDEN = (
    "insert", "update", "delete", "drop", "truncate", "alter", "create",
    "grant", "revoke", "exec", "execute", "merge", "backup", "restore",
    "shutdown", "kill", "sp_", "xp_", "openrowset", "openquery", "openxml",
    "opendatasource",
)


def _strip_sql_comments(sql: str) -> str:
    sql = re.sub(r"--[^\n]*", "", sql)
    sql = re.sub(r"/\*.*?\*/", "", sql, flags=re.DOTALL)
    return sql.strip()


def check_read_only(sql: str) -> tuple[bool, str | None]:
    """Return (ok, reason). Rejects anything that could write or execute."""
    if not isinstance(sql, str) or not sql.strip():
        return False, "SQL is empty"
    cleaned = _strip_sql_comments(sql)
    if not cleaned:
        return False, "SQL is empty after stripping comments"

    # Must start with SELECT or WITH...AS...(
    first_kw = cleaned.split(maxsplit=1)[0].lower()
    if first_kw == "with":
        if not re.match(r"^with\s+\w+\s+as\s*\(", cleaned, re.IGNORECASE):
            return False, "WITH must be a CTE (WITH name AS (...))"
    elif first_kw != "select":
        return False, f"SQL must start with SELECT or WITH (got {first_kw!r})"

    # Reject forbidden keywords anywhere
    for kw in _FORBIDDEN:
        if re.search(rf"\b{re.escape(kw)}\b", cleaned, re.IGNORECASE):
            return False, f"SQL contains forbidden keyword: {kw!r}"

    # SELECT ... INTO creates a table
    if re.search(r"\binto\b", cleaned, re.IGNORECASE):
        return False, "SELECT INTO is forbidden (creates tables)"

    # No multi-statement
    stripped = cleaned.rstrip(";").rstrip()
    if ";" in stripped:
        return False, "Multi-statement SQL is not allowed"

    return True, None


# ---------------------------------------------------------------------------
# Config + connection management
# ---------------------------------------------------------------------------

def load_config() -> dict[str, Any]:
    if not CONFIG_PATH.exists():
        return {"connections": {}}
    try:
        return json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    except Exception as exc:
        raise DbPullError(f"Cannot parse {CONFIG_PATH}: {exc}") from exc


def list_connections() -> list[dict[str, str]]:
    """Return safe metadata about configured connections (no secrets)."""
    try:
        cfg = load_config()
    except DbPullError:
        return []
    out = []
    for name, entry in (cfg.get("connections") or {}).items():
        out.append({
            "name": name,
            "description": entry.get("description", ""),
            "database": entry.get("database", ""),
            "server": entry.get("server", ""),
        })
    return out


def _build_connection_string(entry: dict[str, Any]) -> str:
    driver = entry.get("driver", "ODBC Driver 18 for SQL Server")
    server = entry.get("server")
    database = entry.get("database")
    if not server or not database:
        raise DbPullError("Connection entry must include 'server' and 'database'")

    auth = (entry.get("auth") or "windows").lower()
    parts = [
        f"DRIVER={{{driver}}}",
        f"SERVER={server}",
        f"DATABASE={database}",
    ]
    if auth == "windows":
        parts.append("Trusted_Connection=yes")
    elif auth == "sql":
        user_env = entry.get("username_env")
        pass_env = entry.get("password_env")
        if not user_env or not pass_env:
            raise DbPullError("SQL auth requires 'username_env' and 'password_env'")
        user = os.getenv(user_env)
        pwd = os.getenv(pass_env)
        if not user or not pwd:
            raise DbPullError(f"Missing env vars {user_env}/{pass_env}")
        parts.append(f"UID={user}")
        parts.append(f"PWD={pwd}")
    else:
        raise DbPullError(f"Unknown auth method: {auth!r}")

    parts.append(f"Encrypt={entry.get('encrypt', 'yes')}")
    parts.append(f"TrustServerCertificate={entry.get('trust_server_certificate', 'no')}")
    return ";".join(parts) + ";"


def _json_safe(val: Any) -> Any:
    if val is None or isinstance(val, (bool, int, float, str)):
        return val
    if isinstance(val, (datetime, date)):
        return val.isoformat()
    if isinstance(val, Decimal):
        return float(val)
    if isinstance(val, bytes):
        return val.hex()
    return str(val)


def _audit(entry: dict[str, Any]) -> None:
    try:
        with open(AUDIT_PATH, "a", encoding="utf-8") as f:
            f.write(json.dumps({
                **entry,
                "ts": datetime.now(timezone.utc).isoformat(),
            }) + "\n")
    except Exception:
        pass


# ---------------------------------------------------------------------------
# Public query entry point
# ---------------------------------------------------------------------------

def run_query(
    connection_name: str,
    sql: str,
    params: list[Any] | None = None,
    max_rows: int | None = None,
) -> dict[str, Any]:
    """Execute a read-only query and return rows as JSON-safe values."""
    result: dict[str, Any] = {
        "connection": connection_name,
        "columns": [],
        "rows": [],
        "row_count": 0,
        "truncated": False,
        "error": None,
    }

    if not HAS_PYODBC:
        result["error"] = "pyodbc is not installed. Run: pip install pyodbc"
        return result

    ok, reason = check_read_only(sql)
    if not ok:
        result["error"] = f"Query rejected: {reason}"
        _audit({"connection": connection_name, "sql": sql, "outcome": "rejected",
                "reason": reason})
        return result

    try:
        cfg = load_config()
    except DbPullError as exc:
        result["error"] = str(exc)
        return result

    entry = (cfg.get("connections") or {}).get(connection_name)
    if not entry:
        result["error"] = f"Unknown connection: {connection_name!r}"
        _audit({"connection": connection_name, "sql": sql, "outcome": "unknown_conn"})
        return result

    if not entry.get("enabled", True):
        result["error"] = f"Connection {connection_name!r} is disabled"
        return result

    cap = int(max_rows or entry.get("max_rows") or DEFAULT_MAX_ROWS)
    cap = min(cap, int(entry.get("hard_max_rows") or HARD_MAX_ROWS))

    try:
        conn_str = _build_connection_string(entry)
        timeout = int(entry.get("timeout_seconds", 30))

        with pyodbc.connect(conn_str, timeout=timeout, readonly=True) as conn:
            with conn.cursor() as cursor:
                cursor.execute(sql, tuple(params) if params else ())
                if cursor.description is None:
                    result["error"] = "Query returned no columns"
                    return result
                columns = [d[0] for d in cursor.description]
                raw_rows = cursor.fetchmany(cap + 1)
                truncated = len(raw_rows) > cap
                if truncated:
                    raw_rows = raw_rows[:cap]

                result["columns"] = columns
                result["rows"] = [
                    [_json_safe(v) for v in row] for row in raw_rows
                ]
                result["row_count"] = len(result["rows"])
                result["truncated"] = truncated

        _audit({
            "connection": connection_name,
            "sql": sql,
            "params_count": len(params or []),
            "row_count": result["row_count"],
            "truncated": truncated,
            "outcome": "ok",
        })
    except Exception as exc:
        result["error"] = f"{type(exc).__name__}: {exc}"
        _audit({"connection": connection_name, "sql": sql,
                "outcome": "error", "error": str(exc)})

    return result
