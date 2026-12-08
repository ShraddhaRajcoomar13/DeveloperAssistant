"""Turn the production /projects payload into the registry shape the matching agent expects."""
from project_access import RemoteProjectAccess


def load_workflow_projects(api):
    projects = {}
    for record in api.get_projects():
        if not record.get("available"):
            continue
        projects[record["name"]] = {
            "project_id": record["id"],
            "description": record.get("description", ""),
            "keywords": record.get("keywords", []),
            "log_sources": record.get("log_sources", []),
            "access": RemoteProjectAccess(api, record["id"]),
        }
    return projects