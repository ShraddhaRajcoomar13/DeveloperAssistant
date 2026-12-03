# RAG System Update & Maintenance Guide

Pratish can update the RAG system without retraining the underlying OpenAI or Gemini model. For your current architecture, he should update the knowledge base and rebuild the vector index first.

> **Think of RAG as a librarian:** The language model is the person answering questions, while the vector database is the library. When the library gets new books, you update the index—you don't retrain the librarian.

---

## 1. How Your Current RAG Works

Your existing system relies on the following components:

| Component | Purpose |
| :--- | :--- |
| `train.jsonl` | Training examples used as source material |
| `validation.jsonl` | Examples used for validation |
| `test.jsonl` | Held-out evaluation examples |
| `ingest_doc_rag.py` | Ingests documents and creates embeddings |
| `embeddings/chroma_db/` | Stores the searchable vector index |
| `retrieve_context_rag.py` | Retrieves similar examples |
| `email_classifier_rag.py` | Uses retrieved examples to classify emails |

> **Important Distinction:** Your classifier currently uses retrieved examples in its prompt. That is not the same as fine-tuning model weights.

---

## 2. How Pratish Should Update It

1. **Collect new examples**
   * Gather new emails, confirmed classifications, resolved incidents, and approved technical documentation.
   * Ensure each example has a correct category and, where relevant, a verified resolution.
2. **Clean and validate the data**
   * Remove duplicates and redact passwords, API keys, personal information, and sensitive production data.
   * Correct any incorrect labels before ingestion.
3. **Update the knowledge source**
   * Add the approved examples to the appropriate source files.
   * Keep the existing `test.jsonl` dataset completely separate.
4. **Rebuild or incrementally update ChromaDB**
   * Run the ingestion pipeline to generate embeddings for new material and add it to the vector index.
   * Avoid blindly inserting the same documents repeatedly.
5. **Evaluate retrieval quality**
   * Check whether a query retrieves the genuinely relevant examples, not merely examples with similar wording.
6. **Evaluate classification**
   * Run the existing evaluation scripts against the held-out test set.
   * Compare the new results against the previous baseline before replacing the active index.

---

## 3. Architectural Improvement: Project Log Health Feature

Do not mix raw server logs into your existing email-classification collection. Instead, separate your knowledge collections and analysis engines:

### Email Classification RAG *(Existing)*
* Historical emails
* Classification examples
* Email categories

### Project Intelligence RAG *(New)*
* Project documentation
* Resolved incidents
* Known errors and their solutions
* Architecture and dependency information
* Approved operational runbooks

### Project Log Health *(Separate Deterministic Analysis Engine)*
* Reads actual server logs
* Counts errors and warnings
* Identifies recurring failures
* Measures trends and log coverage

> **Why this matters:** RAG helps explain *why* a particular error has occurred before, whereas deterministic code calculates *how many* errors actually occurred.
>
> **Example Workflow:**
> 1. Server logs show repeated `FileNotFoundError` entries.
> 2. The deterministic metrics engine counts **47 occurrences**.
> 3. **Project Intelligence RAG** retrieves a previous incident involving a missing supplier file.
> 4. The AI agent compares the historical incident with the current evidence and recommends investigation steps.

---

## 4. What Pratish Should Run

On his PC, the workflow should look like this:

```powershell
# Activate the project environment
.\.venv\Scripts\Activate.ps1

# Update the approved knowledge source
# (Add and validate new examples first)

# Rebuild/update the vector database
python ingest_doc_rag.py

# Test retrieval
python evaluate_retrieval_rag.py

# Evaluate classification
python evaluate_rag.py

# Compare against the non-RAG baseline
python evaluate_no_rag.py
```

*Note: Check the exact ingestion arguments and whether `ingest_doc_rag.py` supports incremental updates against its actual implementation before running. Always back up the existing `embeddings/chroma_db/` directory first.*

---

## 5. Recommended: Controlled RAG Update Process

Implement updates as a repeatable, gated pipeline:

| Stage | Approval / Mode |
| :--- | :--- |
| New knowledge submitted | Automatic |
| Data validation and redaction | Automatic, with failures flagged |
| Embedding generation | Automatic |
| Retrieval evaluation | Automatic |
| Classification evaluation | Automatic |
| Promotion of new index | **Human approval** |
| Rollback to previous index | Available on demand |

This provides versioned knowledge bases and prevents a bad batch of examples from silently degrading classifier accuracy.

> **RAG vs. Fine-Tuning:** If you eventually want to fine-tune an OpenAI model, treat that as a separate project. Fine-tuning changes model *behaviour* through training weights, whereas RAG updates the *information* the model can retrieve. Improve your current system through RAG updates first.

---

## Next Step: Build `rag_maintenance.py`

Have Pratish build a `rag_maintenance.py` module that automates the lifecycle:

1. **Ingest** new approved documents and resolved incidents.
2. **Detect duplicates** prior to embedding.
3. **Rebuild or update** the relevant Chroma collection.
4. **Evaluate** retrieval and classification metrics.
5. **Compare** results against the previous baseline version.
6. **Promote or reject** the newly built index.
7. **Maintain a rollback copy** of the previous production index.

This turns RAG from a one-time setup into a reliable, maintainable knowledge system.

BUILT 

## 6. Running `rag_maintenance.py`

Use `rag_maintenance.py` to automate deduplication, ChromaDB backups, index rebuilding, evaluation, and promotion or rollback from PowerShell:

```powershell
# Activate the project environment
.\.venv\Scripts\Activate.ps1

# Interactive run: deduplicates approved records, backs up ChromaDB, rebuilds, evaluates, then prompts to promote or roll back
python rag_maintenance.py --new-records approved_incidents.jsonl --target-jsonl train.jsonl --notes "Added Nov/Dec incidents"

# Non-interactive promotion after verifying evaluation metrics
python rag_maintenance.py --promote --notes "Verified retrieval and classification gains"

# Immediate rollback to the latest backup
python rag_maintenance.py --rollback --notes "Regression on held-out test set"