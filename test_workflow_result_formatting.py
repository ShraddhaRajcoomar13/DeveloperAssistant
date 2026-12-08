"""Tests for parsing triage and maintenance results into the GUI panes."""

from workflow_studio import (
    format_draft,
    format_matched_projects,
    format_workflow_category,
    format_workflow_draft,
)

TRIAGE = {
    "status": "completed",
    "category": "Data Issue",
    "matched_projects": [{"name": "STTT ETL", "reason": "logs show a failure"}],
    "email_response": {
        "provider": "openai",
        "subject": "Re: STTT ETL",
        "response": "We are investigating the overnight run.",
    },
}

MAINTENANCE = {
    "status": "completed",
    "email_category": "Data Issue",
    "matched_projects": [{"name": "STTT ETL", "reason": "logs show a failure"}],
    "email_responses": [
        {
            "project": "STTT ETL",
            "response": {
                "provider": "openai",
                "subject": "Re: STTT ETL",
                "response": "The fix is pending approval.",
            },
            "approval_required": True,
        }
    ],
}


def test_maintenance_category_uses_email_category():
    assert format_workflow_category(MAINTENANCE) == "Data Issue"
    assert format_workflow_category(TRIAGE) == "Data Issue"
    assert format_workflow_category({}) == "—"


def test_matched_projects_render_as_names():
    assert format_matched_projects(MAINTENANCE) == "STTT ETL"
    assert format_matched_projects({"matched_projects": []}) == "—"
    assert format_matched_projects({"projects": {"A": {}, "B": {}}}) == "A, B"


def test_maintenance_draft_is_parsed_per_project():
    text = format_workflow_draft(MAINTENANCE)

    assert "--- STTT ETL ---" in text
    assert "Subject: Re: STTT ETL" in text
    assert "The fix is pending approval." in text
    assert '"email_responses"' not in text


def test_triage_draft_is_unchanged():
    text = format_workflow_draft(TRIAGE)

    assert text == "Subject: Re: STTT ETL\n\nWe are investigating the overnight run."


def test_multiple_project_drafts_are_all_shown():
    result = {
        "status": "completed",
        "email_responses": [
            {"project": "A", "response": {"subject": "S-A", "response": "body-a"}},
            {"project": "B", "response": {"subject": "S-B", "response": "body-b"}},
        ],
    }

    text = format_workflow_draft(result)

    assert "--- A ---" in text and "S-A" in text and "body-a" in text
    assert "--- B ---" in text and "S-B" in text and "body-b" in text


def test_no_match_shows_the_reason_instead_of_raw_json():
    result = {
        "status": "no_project_match",
        "email_category": "Other",
        "matched_projects": [],
        "reason": "No relevant project could be matched to the email.",
    }

    assert format_workflow_draft(result) == result["reason"]


def test_unknown_shape_falls_back_to_json():
    result = {"status": "completed", "something": "else"}

    assert '"something": "else"' in format_workflow_draft(result)


def test_format_draft_handles_strings_and_empty_values():
    assert format_draft("plain") == "plain"
    assert format_draft(None) == ""
    assert format_draft({}) == ""
