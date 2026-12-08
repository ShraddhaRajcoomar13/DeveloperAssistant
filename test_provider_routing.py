"""Tests for provider dispatch and provider threading through the workflows."""

from unittest.mock import patch

import email_classifier_rag as ecr
import email_workflow as ew
import maintenance_workflow as mw


def test_classify_email_routes_to_openai():
    with patch.object(
        ecr, "classify_with_openai", return_value={"category": "Data Issue"}
    ) as openai:
        result = ecr.classify_email("mail", provider="openai")

    assert result["category"] == "Data Issue"
    openai.assert_called_once()


def test_classify_email_routes_to_gemini_case_insensitively():
    with patch.object(
        ecr, "classify_with_gemini", return_value={"category": "Other"}
    ) as gemini:
        result = ecr.classify_email("mail", provider="Gemini")

    assert result["category"] == "Other"
    gemini.assert_called_once()


def test_classify_email_defaults_to_openai():
    with patch.object(ecr, "classify_with_openai") as openai:
        ecr.classify_email("mail")

    openai.assert_called_once()


def test_classify_email_rejects_unknown_provider():
    try:
        ecr.classify_email("mail", provider="acme")
        assert False, "expected ValueError"
    except ValueError as error:
        assert "Unsupported provider" in str(error)


def test_triage_threads_provider_to_classification_and_drafting():
    draft = {"provider": "gemini", "subject": "Re", "response": "body"}

    with (
        patch.object(ew, "retrieve_similar_emails", return_value=[]),
        patch.object(
            ew, "classify_email", return_value={"category": "Data Issue"}
        ) as classify,
        patch.object(
            ew, "match_projects", return_value={"matched_projects": []}
        ),
        patch.object(ew, "draft_email_response", return_value=draft) as draft_fn,
    ):
        result = ew.process_email("mail", {}, {}, provider="gemini")

    assert result["status"] == "no_project_match"
    assert classify.call_args.kwargs["provider"] == "gemini"
    assert draft_fn.call_args.kwargs["provider"] == "gemini"


def test_maintenance_threads_provider_to_classification():
    with (
        patch.object(mw, "retrieve_similar_emails", return_value=[]),
        patch.object(
            mw, "classify_email", return_value={"category": "Other"}
        ) as classify,
        patch.object(
            mw, "match_projects", return_value={"matched_projects": []}
        ),
    ):
        result = mw.process_maintenance_email(
            email="mail",
            projects={},
            logs_by_project={},
            workspace_root=None,
            provider="gemini",
        )

    assert result["status"] == "no_project_match"
    assert classify.call_args.kwargs["provider"] == "gemini"
