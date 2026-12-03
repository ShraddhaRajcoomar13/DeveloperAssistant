
import json
from pathlib import Path

from retrieve_context_rag import retrieve_similar_emails


TEST_FILE = Path("test.jsonl")


def load_test_data():

    records = []

    with open(TEST_FILE, "r", encoding="utf-8") as file:

        for line_number, line in enumerate(file, start=1):

            if not line.strip():
                continue

            record = json.loads(line)
            messages = record["messages"]

            email = next(
                m["content"] for m in messages
                if m["role"] == "user"
            )

            answer = next(
                m["content"] for m in messages
                if m["role"] == "assistant"
            )

            records.append({
                "id": f"test_{line_number:03d}",
                "email": email,
                "actual": json.loads(answer)["category"]
            })

    return records


def evaluate_retrieval():

    records = load_test_data()

    hits = 0

    print("Evaluating retrieval quality...\n")

    for record in records:

        examples = retrieve_similar_emails(
        record["email"],
        top_k=5
    )

        retrieved_categories = [
            example["category"] for example in examples
        ]

        hit = record["actual"] in retrieved_categories

        if hit:
            hits += 1

        print(record["id"])
        print("Actual:", record["actual"])
        print("Retrieved:", retrieved_categories)
        print("Hit:", hit)
        print("-" * 50)

    hit_rate = hits / len(records)

    print("\n========== RETRIEVAL RESULTS ==========")
    print("Total emails:", len(records))
    print("Retrieval hits:", hits)
    print("Retrieval misses:", len(records) - hits)
    print("Hit@3:", round(hit_rate, 4))


if __name__ == "__main__":
    evaluate_retrieval()
