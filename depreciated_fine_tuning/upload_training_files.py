
from openai import OpenAI
from dotenv import load_dotenv
from pathlib import Path

load_dotenv()
client = OpenAI()

FILES = {
    "training": Path("train.jsonl"),
    "validation": Path("validation.jsonl")
}

uploaded = {}

for name, path in FILES.items():

    if not path.exists():
        raise FileNotFoundError(path)

    print(f"Uploading {name}: {path}")

    with path.open("rb") as file:
        result = client.files.create(
            file=file,
            purpose="fine-tune"
        )

    uploaded[name] = result.id

    print(f"{name} file ID: {result.id}")

print("\n===== UPLOAD COMPLETE =====")

print("Training ID:", uploaded["training"])
print("Validation ID:", uploaded["validation"])
