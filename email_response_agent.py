
import os
import json

from dotenv import load_dotenv
from openai import OpenAI
from google import genai
from google.genai import types


# ---------------------------------------
# Configuration
# ---------------------------------------

load_dotenv()

OPENAI_MODEL = os.getenv(
    "OPENAI_MODEL",
    "gpt-4.1-mini-2025-04-14"
)

GEMINI_MODEL = os.getenv(
    "GEMINI_MODEL",
    "gemini-3.8-flash"
)


# ---------------------------------------
# Agent instructions
# ---------------------------------------

SYSTEM_INSTRUCTIONS = """
You are a professional business email response agent.

Your responsibility is to draft clear, professional and
contextually appropriate responses to incoming emails.

Rules:
1. Maintain a polite, professional business tone.
2. Address the sender's actual concern or request.
3. Use investigation findings when they are provided.
4. Never invent technical findings or claim that work
   has been completed when it has not.
5. Do not promise deadlines or actions that are not confirmed.
6. If information is insufficient, acknowledge this honestly.
7. Keep responses concise but informative.
8. Do not send emails. Only generate drafts.
"""


# ---------------------------------------
# Build response prompt
# ---------------------------------------

def build_response_prompt(
    email,
    category,
    investigation=None,
    fix_status=None
):

    context = {
        "original_email": email,
        "category": category,
        "investigation_findings": investigation or
            "No investigation findings provided.",
        "fix_status": fix_status or
            "No fix status provided."
    }

    return f"""
Draft a professional email response using the
following information.

{json.dumps(context, indent=2)}

Return:
- A suitable email subject.
- A professional email response.
"""


# ---------------------------------------
# OpenAI response agent
# ---------------------------------------

def draft_with_openai(prompt):

    client = OpenAI()

    response = client.responses.create(
        model=OPENAI_MODEL,
        instructions=SYSTEM_INSTRUCTIONS,
        input=prompt,
        temperature=0,
        text={
            "format": {
                "type": "json_schema",
                "name": "email_response",
                "strict": True,
                "schema": {
                    "type": "object",
                    "properties": {
                        "subject": {
                            "type": "string"
                        },
                        "response": {
                            "type": "string"
                        }
                    },
                    "required": [
                        "subject",
                        "response"
                    ],
                    "additionalProperties": False
                }
            }
        }
    )

    return json.loads(response.output_text)


# ---------------------------------------
# Gemini response agent
# ---------------------------------------

def draft_with_gemini(prompt):

    client = genai.Client(
        api_key=os.getenv("GEMINI_API_KEY")
    )

    response = client.models.generate_content(
        model=GEMINI_MODEL,
        contents=SYSTEM_INSTRUCTIONS + "\n" + prompt,
        config=types.GenerateContentConfig(
            temperature=0,
            response_mime_type="application/json",
            response_schema={
                "type": "OBJECT",
                "properties": {
                    "subject": {
                        "type": "STRING"
                    },
                    "response": {
                        "type": "STRING"
                    }
                },
                "required": [
                    "subject",
                    "response"
                ]
            }
        )
    )

    return json.loads(response.text)


# ---------------------------------------
# Main agent interface
# ---------------------------------------

def draft_email_response(
    email,
    category,
    investigation=None,
    fix_status=None,
    provider="openai"
):

    prompt = build_response_prompt(
        email=email,
        category=category,
        investigation=investigation,
        fix_status=fix_status
    )

    provider = provider.lower()

    if provider == "openai":
        result = draft_with_openai(prompt)

    elif provider == "gemini":
        result = draft_with_gemini(prompt)

    else:
        raise ValueError(
            f"Unsupported provider: {provider}"
        )

    return {
        "provider": provider,
        "subject": result["subject"],
        "response": result["response"],
        "status": "draft"
    }
