
import os
import requests
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("OPENAI_API_KEY")

if not api_key:
    raise ValueError("OpenAI API key not found")

response = requests.get(
    "https://api.openai.com/v1/fine_tuning/model_limits",
    headers={"Authorization": f"Bearer {api_key}"},
    timeout=30
)

print("Status:", response.status_code)
print(response.text)
response.raise_for_status()
