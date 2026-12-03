
import chromadb

DB_DIRECTORY = "embeddings/chroma_db"
COLLECTION_NAME = "email_classification"


def retrieve_similar_emails(email, top_k=3):

    client = chromadb.PersistentClient(
        path=DB_DIRECTORY
    )

    collection = client.get_collection(
        name=COLLECTION_NAME
    )

    results = collection.query(
        query_texts=[email],
        n_results=top_k
    )

    retrieved_examples = []

    for i in range(len(results["ids"][0])):

        retrieved_examples.append({
            "email": results["documents"][0][i],
            "category": results["metadatas"][0][i]["category"],
            "distance": results["distances"][0][i]
        })

    return retrieved_examples


if __name__ == "__main__":

    test_email = """
    Subject: ETL process failed

    The overnight customer data pipeline
    stopped running after the deployment.
    Please investigate.
    """

    examples = retrieve_similar_emails(test_email)

    print("\n===== RETRIEVED EMAILS =====")

    for index, example in enumerate(examples, start=1):

        print(f"\nExample {index}")
        print("Category:", example["category"])
        print("Distance:", round(example["distance"], 4))
        print("Email:", example["email"][:250])
