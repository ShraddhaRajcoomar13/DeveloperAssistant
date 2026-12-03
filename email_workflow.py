
from email_classifier_rag import classify_with_openai
from retrieve_context_rag import retrieve_similar_emails
from project_matching_agent import match_projects
from log_investigation_agent import investigate_issue
from email_response_agent import draft_email_response


def process_email(email, projects, logs_by_project):
    """
    Coordinates the email classification,
    project matching, investigation and response agents.

    logs_by_project:
        Dictionary containing logs for each project.
        Initially simulated; later supplied by the production server.
    """

    # 1. Classify the incoming email
    examples = retrieve_similar_emails(email)

    classification = classify_with_openai(
        email,
        examples=examples,
        use_rag=True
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
                fix_status="No investigation performed."
            )
        }

    # 3. Investigate each matched project
    investigations = []

    for match in matched_projects:
        project_name = match["name"]

        project_details = projects[project_name]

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
        fix_status="Investigation completed. No automated code changes performed."
    )

    return {
        "status": "completed",
        "category": category,
        "matched_projects": matched_projects,
        "investigations": investigations,
        "email_response": response,
        "approval_required": True
    }
