
import json
import csv

from pathlib import Path
from sklearn.metrics import accuracy_score, classification_report

from email_classifier_rag import (
    classify_with_openai,
    classify_with_gemini,
    CATEGORIES
)


TEST_FILE = Path("test.jsonl")
OUTPUT_FILE = Path("no_rag_evaluation_results.csv")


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


def evaluate():

    test_records = load_test_data()
    results = []

    print("Test emails:", len(test_records))
    print("Starting NO-RAG evaluation...\n")

    for index, record in enumerate(test_records, start=1):

        print(f"[{index}/{len(test_records)}] {record['id']}")

        email = record["email"]

        row = {
            "id": record["id"],
            "actual": record["actual"]
        }

        try:
            result = classify_with_openai(
                email,
                use_rag=False
            )

            row["openai_prediction"] = result["category"]
            row["openai_latency"] = result["latency_seconds"]

        except Exception as error:
            print("OpenAI error:", error)
            row["openai_prediction"] = None

        try:
            result = classify_with_gemini(
                email,
                use_rag=False
            )

            row["gemini_prediction"] = result["category"]
            row["gemini_latency"] = result["latency_seconds"]

        except Exception as error:
            print("Gemini error:", error)
            row["gemini_prediction"] = None

        results.append(row)

        print("Actual:", record["actual"])
        print("OpenAI:", row["openai_prediction"])
        print("Gemini:", row["gemini_prediction"])

    with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as file:

        writer = csv.DictWriter(
            file,
            fieldnames=list(results[0].keys())
        )

        writer.writeheader()
        writer.writerows(results)

    actual = [row["actual"] for row in results]

    for provider in ["openai", "gemini"]:

        predictions = [
            row[f"{provider}_prediction"]
            for row in results
        ]

        valid = [
            (a, p)
            for a, p in zip(actual, predictions)
            if p is not None
        ]

        if not valid:
            print(f"No valid predictions for {provider}")
            continue

        y_true, y_pred = zip(*valid)

        print(f"\n{'=' * 45}")
        print(provider.upper(), "NO-RAG EVALUATION")
        print(f"{'=' * 45}")

        print("Successful predictions:", len(valid), "/", len(results))

        print(
            "Accuracy:",
            round(accuracy_score(y_true, y_pred), 4)
        )

        print(classification_report(
            y_true,
            y_pred,
            labels=CATEGORIES,
            zero_division=0
        ))

    print("\nResults saved to:", OUTPUT_FILE)


if __name__ == "__main__":
    evaluate()
