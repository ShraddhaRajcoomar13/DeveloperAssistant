
from retrieve_context_rag import retrieve_similar_emails

from email_classifier_rag import (
    classify_with_openai,
    classify_with_gemini
)


# ---------------------------------------
# Incoming email
# ---------------------------------------

email = """
Subject: ETL process failed overnight

The customer data pipeline stopped processing
files after yesterday's deployment.

Please investigate.
"""


# ---------------------------------------
# Retrieve relevant examples
# ---------------------------------------

print("\nRetrieving similar emails...")

examples = retrieve_similar_emails(
    email,
    top_k=3
)

print("Retrieved examples:", len(examples))


# ---------------------------------------
# Display retrieved categories
# ---------------------------------------

for index, example in enumerate(examples, start=1):

    print(
        f"Example {index}: "
        f"{example['category']} "
        f"(distance: {example['distance']:.4f})"
    )


# ---------------------------------------
# OpenAI classification
# ---------------------------------------

print("\nCalling OpenAI...")

openai_result = classify_with_openai(
    email,
    examples
)


# ---------------------------------------
# Gemini classification
# ---------------------------------------

print("\nCalling Gemini...")

gemini_result = classify_with_gemini(
    email,
    examples
)


# ---------------------------------------
# Compare results
# ---------------------------------------

results = [openai_result, gemini_result]

print("\n========== COMPARISON ==========")

for result in results:

    print(f"\nProvider: {result['provider']}")
    print(f"Model: {result['model']}")
    print(f"Category: {result['category']}")
    print(f"Latency: {result['latency_seconds']} seconds")
    print(f"Input tokens: {result['input_tokens']}")
    print(f"Output tokens: {result['output_tokens']}")


print("\n========== AGREEMENT ==========")

if openai_result["category"] == gemini_result["category"]:

    print("Both models agree.")

else:

    print("Models disagree.")
    print("OpenAI:", openai_result["category"])
    print("Gemini:", gemini_result["category"])
