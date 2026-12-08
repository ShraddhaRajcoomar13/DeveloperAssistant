"""Regression tests for the project metadata handed to triage agents."""

import json
from unittest.mock import patch

import email_workflow as ew


class FakeAccess:
    """Stands in for RemoteProjectAccess: deliberately not JSON serialisable."""


def test_triage_strips_access_before_log_investigation():
    projects = {
        "sttt": {
            "project_id": "sttt",
            "description": "STTT import",
            "log_sources": ["app"],
            "access": FakeAccess(),
        }
    }

    with (
        patch.object(ew, "retrieve_similar_emails", return_value=[]),
        patch.object(ew, "classify_email", return_value={"category": "ETL_Job_Failure"}),
        patch.object(
            ew,
            "match_projects",
            return_value={"matched_projects": [{"name": "sttt"}]},
        ),
        patch.object(ew, "investigate_issue", return_value={"status": "ok"}) as investigate,
        patch.object(
            ew,
            "draft_email_response",
            return_value={"subject": "Re", "response": "body"},
        ),
    ):
        result = ew.process_email("mail", projects, {"sttt": ["log line"]})

    assert result["status"] == "completed"
    sent_project = investigate.call_args.kwargs["project"]
    assert "access" not in sent_project
    assert sent_project["project_id"] == "sttt"
    # The agent's own serialisation step must not raise.
    json.dumps({"project": sent_project})


def test_triage_still_passes_local_project_fields():
    projects = {"local": {"location": "C:/tmp/local", "description": "local project"}}

    with (
        patch.object(ew, "retrieve_similar_emails", return_value=[]),
        patch.object(ew, "classify_email", return_value={"category": "Other"}),
        patch.object(
            ew,
            "match_projects",
            return_value={"matched_projects": [{"name": "local"}]},
        ),
        patch.object(ew, "investigate_issue", return_value={"status": "ok"}) as investigate,
        patch.object(
            ew,
            "draft_email_response",
            return_value={"subject": "Re", "response": "body"},
        ),
    ):
        ew.process_email("mail", projects, {})

    sent_project = investigate.call_args.kwargs["project"]
    assert sent_project == {
        "location": "C:/tmp/local",
        "description": "local project",
    }
