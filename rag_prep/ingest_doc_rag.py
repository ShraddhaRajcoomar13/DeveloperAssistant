
import json
from pathlib import Path

import chromadb


# -----------------------------------
# Configuration
# -----------------------------------

DATA_FILE = Path("train.jsonl")
DB_DIRECTORY = Path("embeddings/chroma_db")
COLLECTION_NAME = "email_classification"


# -----------------------------------
# Read and extract training examples
# -----------------------------------

def load_training_data(file_path):

    records = []

    with open(file_path, "r", encoding="utf-8") as file:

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

            category = json.loads(answer)["category"]

            records.append({
                "id": f"train_{line_number:03d}",
                "email": email,
                "category": category
            })

    return records


# -----------------------------------
# Store records in ChromaDB
# -----------------------------------

def ingest():

    records = load_training_data(DATA_FILE)

    client = chromadb.PersistentClient(
        path=str(DB_DIRECTORY)
    )

    collection = client.get_or_create_collection(
        name=COLLECTION_NAME,
        metadata={"description": "Labelled email classification examples"}
    )

    # Replace existing records to prevent duplicates
    existing = collection.get()

    if existing["ids"]:
        collection.delete(ids=existing["ids"])

    collection.add(
        ids=[record["id"] for record in records],

        documents=[
            record["email"] for record in records
        ],

        metadatas=[
            {"category": record["category"]}
            for record in records
        ]
    )

    print("\n===== INGESTION COMPLETE =====")
    print("Records loaded:", len(records))
    print("Records stored:", collection.count())
    print("Categories:", sorted({
        record["category"] for record in records
    }))


if __name__ == "__main__":
    ingest()
