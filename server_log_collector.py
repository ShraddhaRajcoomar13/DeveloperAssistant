"""Collect logs, grouped errors and dependency health for one remote project."""


def collect_project_logs_via_api(api, project_id, sources=None, since_minutes=1440, since_hours=24):
    sources = sources or [None]
    logs_by_source, errors_by_source = {}, {}
    for src in sources:
        key = src or "default"
        logs_by_source[key] = api.get_logs(project_id, source=src, since_minutes=since_minutes)
        errors_by_source[key] = api.get_errors(project_id, source=src, since_hours=since_hours)
    deps = api.get_dependencies(project_id)
    return {
        "logs": logs_by_source,
        "errors": errors_by_source,
        "dependencies": deps,
        "complete": _is_complete(logs_by_source, errors_by_source, deps),
    }


def _is_complete(logs_by_source, errors_by_source, deps):
    if deps.get("scan_limit_reached") or deps.get("unreadable_files"):
        return False
    for payload in list(logs_by_source.values()) + list(errors_by_source.values()):
        if payload.get("scan_limit_reached") or payload.get("unreadable_files"):
            return False
    return True


def format_for_agent(payload):
    """Flatten a health payload into the plain-text log block the LLM agents consume."""
    lines = []
    for source, logs in payload["logs"].items():
        lines.append(f"=== logs [{source}] ===")
        for entry in logs.get("entries", []):
            lines.append(str(entry))
    for source, errors in payload["errors"].items():
        lines.append(f"=== errors [{source}] ===")
        for group in errors.get("groups", []):
            lines.append(
                f"{group.get('signature')} | count={group.get('count')} "
                f"first={group.get('first_seen')} last={group.get('last_seen')}"
            )
            if group.get("latest_traceback"):
                lines.append(group["latest_traceback"])
    if not payload["complete"]:
        lines.append("=== scan incomplete (scan_limit_reached or unreadable_files) ===")
    return "\n".join(lines)