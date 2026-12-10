
from email_classifier_rag import classify_email
from retrieve_context_rag import retrieve_similar_emails
from project_matching_agent import match_projects
from log_investigation_agent import investigate_issue
from email_response_agent import draft_email_response


def process_email(email, projects, logs_by_project, provider="openai"):
    """
    Coordinates the email classification,
    project matching, investigation and response agents.

    provider:
        LLM provider for classification and reply drafting
        (`openai` or `gemini`).

    logs_by_project:
        Dictionary containing logs for each project.
        Initially simulated; later supplied by the production server.
    """

    # 1. Classify the incoming email
    examples = retrieve_similar_emails(email)

    classification = classify_email(
        email,
        examples=examples,
        use_rag=True,
        provider=provider
    )

    category = classification["category"]

    # 2. Match the email to relevant projects
    matching_result = match_projects(
        email=email,
        projects=projects
    )

    matched_projects = matching_result["matched_projects"]

    if not matched_projects:
        return {
            "status": "no_project_match",
            "category": category,
            "response": draft_email_response(
                email=email,
                category=category,
                investigation="No relevant project was identified.",
                fix_status="No investigation performed.",
                provider=provider
            )
        }

    # 3. Investigate each matched project
    investigations = []

    for match in matched_projects:
        project_name = match["name"]

        # Registry entries carry a RemoteProjectAccess object used by the
        # codebase investigator. The log investigation agent serialises its
        # project metadata with json.dumps, so strip non-serialisable extras.
        project_details = {
            key: value
            for key, value in projects[project_name].items()
            if key != "access"
        }

        project_logs = logs_by_project.get(
            project_name,
            []
        )

        investigation = investigate_issue(
            email=email,
            category=category,
            project=project_details,
            logs=project_logs
        )

        investigations.append({
            "project": project_name,
            "investigation": investigation
        })

    # 4. Prepare investigation context for response agent
    investigation_context = "\n".join(
        [
            f"Project: {item['project']}\n"
            f"Findings: {item['investigation']}"
            for item in investigations
        ]
    )

    # 5. Draft email response
    response = draft_email_response(
        email=email,
        category=category,
        investigation=investigation_context,
        fix_status="Investigation completed. No automated code changes performed.",
        provider=provider
    )

    return {
        "status": "completed",
        "category": category,
        "matched_projects": matched_projects,
        "investigations": investigations,
        "email_response": response,
        "approval_required": True
    }
