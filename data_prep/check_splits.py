
import json
from pathlib import Path
from collections import Counter

FILES = {
    "train": "train.jsonl",
    "validation": "validation.jsonl",
    "test": "test.jsonl"
}

def load_records(filename):
    records = []

    with open(filename, encoding="utf-8") as f:
        for line in f:
            if line.strip():
                records.append(json.loads(line))

    return records

datasets = {
    name: load_records(filename)
    for name, filename in FILES.items()
}

all_emails = {}

for split, records in datasets.items():
    emails = set()

    print(f"\n===== {split.upper()} =====")
    print("Examples:", len(records))

    categories = Counter()

    for record in records:
        messages = record["messages"]
        email = messages[0]["content"]
        category = json.loads(
            messages[1]["content"]
        )["category"]

        emails.add(email)
        categories[category] += 1

    print("Categories:", dict(categories))

    for email in emails:
        if email in all_emails:
            raise ValueError(
                f"Duplicate email across {split} "
                f"and {all_emails[email]}"
            )

        all_emails[email] = split

print("\nAll splits are independent.")
print("Total examples:", len(all_emails))
