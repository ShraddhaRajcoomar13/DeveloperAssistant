
import os
import json

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

OPENAI_MODEL = os.getenv(
    "OPENAI_MODEL",
    "gpt-4.1-mini-2025-04-14"
)

SYSTEM_INSTRUCTIONS = """
You are an independent Software Maintenance Plan Evaluator.

Your responsibility is to evaluate a proposed maintenance plan
against the original investigation evidence.

You are an independent reviewer. You did not create the plan.

Evaluate the following:

1. Does the plan address the identified root cause?
2. Are proposed changes supported by investigation evidence?
3. Does the plan introduce unnecessary code changes?
4. Are affected files and functions correctly identified?
5. Are dependencies and side effects considered?
6. Is backward compatibility addressed?
7. Is the testing strategy sufficient?
8. Are risks and unresolved questions identified?

Decision rules:

- APPROVE: The plan is justified, sufficiently complete,
  and safe to proceed with.
- REVISE: The plan has correct foundations but needs
  specific improvements before implementation.
- REJECT: The plan is fundamentally incorrect,
  unsupported by evidence, or unsafe.

Important:

- Do not invent facts or source files.
- Do not approve a plan simply because it sounds reasonable.
- If investigation evidence is insufficient, do not approve.
- If no code change is necessary, do not demand one.
- Distinguish operational improvements from code changes.
- Explain every rejection or requested revision.
- Do not modify code.
"""


def evaluate_maintenance_plan(
    email,
    category,
    project,
    investigation,
    maintenance_plan
):

    client = OpenAI()

    evaluation_context = {
        "email": email,
        "category": category,
        "project": project,
        "investigation": investigation,
        "maintenance_plan": maintenance_plan
    }

    prompt = f"""
Independently evaluate the proposed maintenance plan.

Compare it against the original investigation evidence.

{json.dumps(evaluation_context, indent=2)}

Return a clear decision and explain your reasoning.
Identify any problems that must be corrected before
implementation can proceed.
"""

    response = client.responses.create(
        model=OPENAI_MODEL,
        instructions=SYSTEM_INSTRUCTIONS,
        input=prompt,
        temperature=0,
        text={
            "format": {
                "type": "json_schema",
                "name": "plan_evaluation",
                "strict": True,
                "schema": {
                    "type": "object",
                    "properties": {
                        "decision": {
                            "type": "string",
                            "enum": [
                                "APPROVE",
                                "REVISE",
                                "REJECT"
                            ]
                        },
                        "evaluation_summary": {
                            "type": "string"
                        },
                        "strengths": {
                            "type": "array",
                            "items": {
                                "type": "string"
                            }
                        },
                        "issues": {
                            "type": "array",
                            "items": {
                                "type": "string"
                            }
                        },
                        "required_changes": {
                            "type": "array",
                            "items": {
                                "type": "string"
                            }
                        },
                        "safety_assessment": {
                            "type": "string"
                        },
                        "implementation_allowed": {
                            "type": "boolean"
                        }
                    },
                    "required": [
                        "decision",
                        "evaluation_summary",
                        "strengths",
                        "issues",
                        "required_changes",
                        "safety_assessment",
                        "implementation_allowed"
                    ],
                    "additionalProperties": False
                }
            }
        }
    )

    result = json.loads(response.output_text)

    # Enforce the approval boundary independently
    # of the model's implementation_allowed response.
    result["implementation_allowed"] = (
        result["decision"] == "APPROVE"
    )

    return {
        "project": project.get("name", "Unknown"),
        "evaluation": result,
        "status": "evaluation_completed"
    }
