
from email_response_agent import draft_email_response


# ---------------------------------------
# Test email
# ---------------------------------------

email = """
Subject: ETL Job Failure

Good morning,

The overnight ETL process failed again.
We are unable to load the supplier data into the database.

Could someone investigate and advise what caused the failure?

Regards,
John
"""


# ---------------------------------------
# Simulated investigation findings
# ---------------------------------------

investigation = """
The ETL job failed because the expected supplier
input file was not present in the source directory.

No database errors were detected.
"""


# ---------------------------------------
# Generate response
# ---------------------------------------

print("Generating professional email response...\n")

result = draft_email_response(
    email=email,
    category="ETL_Job_Failure",
    investigation=investigation,
    fix_status="No code changes have been made.",
    provider="openai"
)


# ---------------------------------------
# Display result
# ---------------------------------------

print("=" * 55)
print("EMAIL RESPONSE AGENT")
print("=" * 55)

print("\nProvider:", result["provider"])
print("Status:", result["status"])

print("\nSubject:")
print(result["subject"])

print("\nResponse:")
print(result["response"])

print("\n" + "=" * 55)
