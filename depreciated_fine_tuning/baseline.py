
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI()

response = client.responses.create(
    model="gpt-4.1-mini-2025-04-14",
    instructions="""
    You are an email classification assistant.

    Classify the email into one of these categories:
    - Sales
    - Support
    - Billing
    - General

    Return only the category.
    """,
    input="""
    Subject: Payment not reflecting

    Hi, I made a payment yesterday but
    my account still shows an outstanding balance.
    Please investigate.
    """
)

print("Classification:", response.output_text)
print("Input tokens:", response.usage.input_tokens)
print("Output tokens:", response.usage.output_tokens)
