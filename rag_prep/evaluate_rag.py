
import json
from pathlib import Path

from retrieve_context_rag import retrieve_similar_emails


TEST_FILE = Path("test.jsonl")
TOP_K = 5


def load_test_data():

    records = []

    with open(TEST_FILE, "r", encoding="utf-8") as file:

        for line_number, line in enumerate(file, start=1):

            if not line.strip():
                continue

            record = json.loads(line)
            messages = record["messages"]

            email = next(
                message["content"]
                for message in messages
                if message["role"] == "user"
            )

            answer = next(
                message["content"]
                for message in messages
                if message["role"] == "assistant"
            )

            records.append({
                "id": f"test_{line_number:03d}",
                "email": email,
                "actual": json.loads(answer)["category"]
            })

    return records


def evaluate_retrieval():

    records = load_test_data()

    hits_1 = 0
    hits_3 = 0
    hits_5 = 0

    print("Test emails:", len(records))
    print("Evaluating retrieval quality...\n")

    for record in records:

        examples = retrieve_similar_emails(
            record["email"],
            top_k=TOP_K
        )

        retrieved_categories = [
            example["category"]
            for example in examples
        ]

        hit_at_1 = record["actual"] in retrieved_categories[:1]
        hit_at_3 = record["actual"] in retrieved_categories[:3]
        hit_at_5 = record["actual"] in retrieved_categories[:5]

        hits_1 += hit_at_1
        hits_3 += hit_at_3
        hits_5 += hit_at_5

        print(record["id"])
        print("Actual:", record["actual"])
        print("Retrieved:", retrieved_categories)
        print("Hit@1:", hit_at_1)
        print("Hit@3:", hit_at_3)
        print("Hit@5:", hit_at_5)
        print("-" * 50)

    total = len(records)

    print("\n========== RETRIEVAL RESULTS ==========")
    print("Total emails:", total)
    print("Hit@1:", f"{hits_1}/{total}", round(hits_1 / total, 4))
    print("Hit@3:", f"{hits_3}/{total}", round(hits_3 / total, 4))
    print("Hit@5:", f"{hits_5}/{total}", round(hits_5 / total, 4))


if __name__ == "__main__":
    evaluate_retrieval()
