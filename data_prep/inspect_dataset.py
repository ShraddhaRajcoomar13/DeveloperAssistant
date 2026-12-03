
import json
from pathlib import Path
from collections import Counter, defaultdict

# Change this to your actual filename
INPUT_FILE = Path("test.jsonl")

def inspect_dataset(path):
    if not path.exists():
        raise FileNotFoundError(f"Dataset not found: {path}")

    records = []
    errors = []
    email_labels = defaultdict(set)

    with path.open("r", encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):
            if not line.strip():
                continue

            try:
                record = json.loads(line)

                messages = record["messages"]

                if len(messages) != 2:
                    raise ValueError("Expected exactly 2 messages")

                user_msg, assistant_msg = messages

                if user_msg["role"] != "user":
                    raise ValueError("First message must be user")

                if assistant_msg["role"] != "assistant":
                    raise ValueError("Second message must be assistant")

                if not isinstance(user_msg["content"], str):
                    raise ValueError("User content must be text")

                if not user_msg["content"].strip():
                    raise ValueError("Empty email content")

                if not isinstance(assistant_msg["content"], str):
                    raise ValueError("Assistant content must be text")

                label_data = json.loads(assistant_msg["content"])

                if set(label_data) != {"category"}:
                    raise ValueError("Expected only category field")

                category = label_data["category"]

                if not isinstance(category, str) or not category.strip():
                    raise ValueError("Invalid category")

                records.append((user_msg["content"], category))

                email_labels[user_msg["content"]].add(category)

            except Exception as error:
                errors.append((line_number, str(error)))

    categories = Counter(label for _, label in records)

    print("\n===== DATASET REPORT =====")
    print("Valid examples:", len(records))
    print("Invalid examples:", len(errors))
    print("Unique emails:", len(email_labels))

    print("\n===== CATEGORY DISTRIBUTION =====")

    for category, count in categories.most_common():
        print(f"{category}: {count} ({count / len(records):.1%})")

    duplicates = {
        email: labels
        for email, labels in email_labels.items()
        if len(labels) > 1
    }

    print("\n===== DUPLICATE CHECK =====")
    print("Repeated email texts:", len(records) - len(email_labels))
    print("Conflicting labels:", len(duplicates))

    if errors:
        print("\n===== ERRORS =====")
        for line, error in errors[:20]:
            print(f"Line {line}: {error}")

    if duplicates:
        print("\nWARNING: Some identical emails have conflicting labels.")

    return records, categories


if __name__ == "__main__":
    inspect_dataset(INPUT_FILE)
