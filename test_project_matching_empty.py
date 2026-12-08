"""Tests for the empty-project-registry case in project matching."""

from unittest.mock import patch

from project_matching_agent import match_projects


NO_MATCH = {
    "matched_projects": [],
    "project_details": {},
    "status": "no_match",
}


def test_empty_registry_returns_no_match_without_calling_the_model():
    with patch("project_matching_agent.OpenAI") as openai:
        result = match_projects("Please fix the ETL job.", {})

    assert result == NO_MATCH
    openai.assert_not_called()


def test_missing_registry_returns_no_match():
    with patch("project_matching_agent.OpenAI") as openai:
        result = match_projects("Please fix the ETL job.", None)

    assert result == NO_MATCH
    openai.assert_not_called()
