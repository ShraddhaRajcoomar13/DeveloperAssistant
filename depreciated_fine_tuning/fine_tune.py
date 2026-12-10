
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()
client = OpenAI()

job = client.fine_tuning.jobs.create(
    training_file="file-JEPGCiPZR48H3N4nyGn71k",
    validation_file="file-DtiagHVuQhKa8hAQ2AVvvE",
    model="gpt-4.1-mini-2025-04-14",
    suffix="email-classifier",
    seed=42,
    method={
        "type": "supervised",
        "supervised": {
            "hyperparameters": {
                "n_epochs": 3
            }
        }
    }
)

print("Fine-tuning job created!")
print("Job ID:", job.id)
print("Status:", job.status)
print("Base model:", job.model)
