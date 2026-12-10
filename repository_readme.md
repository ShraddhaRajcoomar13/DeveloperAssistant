# Email Triage & Automated Software Maintenance System

An AI-assisted email triage, log investigation, and gated software maintenance platform built with Python, Retrieval-Augmented Generation (RAG), multi-agent orchestration, and a `PySide6` desktop interface (`Workflow Studio`).

---

## Key Capabilities

* **Email Triage & Drafted Responses (`email_workflow.py`):** Retrieves historical examples via ChromaDB RAG, classifies incoming support/incident emails, matches them to registered projects, and drafts professional responses using OpenAI or Gemini.
* **Gated Maintenance & Code Repair (`maintenance_workflow.py`):** Extends email triage with codebase discovery (`REPO_MAP.md`), root-cause log investigation, structured maintenance planning, independent plan evaluation, human-in-the-loop approval gates, isolated workspace creation, AST-validated code modifications, and automated test/repair loops.
* **Proactive Project Log Health Monitoring (`log_health_agent.py`):** Collects per-project logs from configuration and project log directories (`<project>/log/` and `*.log`) and evaluates operational health (`HEALTHY`, `DEGRADED`, `CRITICAL`, or `UNKNOWN`).
* **Desktop Control Center (`workflow_studio.py`):** A non-blocking `PySide6` GUI to fetch inbox emails, configure models and projects, run workflows, approve/reject maintenance plans, inspect full JSON outputs, and run log health checks.

---

## Repository Architecture

### Core Workflows & Desktop App
| File | Purpose |
| :--- | :--- |
| `workflow_studio.py` | `PySide6` desktop GUI for running workflows, fetching emails, editing configs, approving plans, and viewing log health. |
| `email_workflow.py` | Coordinates RAG retrieval, email classification, project matching, and email response drafting (`process_email`). |
| `maintenance_workflow.py` | End-to-end maintenance pipeline with plan normalization, evaluation, human approval callback, and workspace execution (`process_maintenance_email`). |
| `email_reader.py` | Adapter module (`fetch_recent_emails`, `format_email_for_editor`) connecting an inbox source (e.g., Outlook/`pywin32`, IMAP, Graph) to the UI. |

### Specialized Agents & Execution Safety
| File | Purpose |
| :--- | :--- |
| `email_classifier_rag.py` | Classifies incoming email intent with OpenAI or Gemini using RAG examples. |
| `retrieve_context_rag.py` | Queries ChromaDB (`embeddings/chroma_db`) for similar historical emails. |
| `project_matching_agent.py` | Matches incoming issues to configured projects. |
| `log_investigation_agent.py` | Analyzes project logs against reported email symptoms. |
| `codebase_intelligence_agent.py` | Performs recursive codebase discovery using `REPO_MAP.md` and source inspection. |
| `maintenance_planning_agent.py` | Generates structured maintenance plans for identified issues. |
| `plan_evaluation_agent.py` | Independently reviews maintenance plans before implementation is permitted. |
| `isolated_workspace_manager.py` | Creates secure, sanitized project copies excluding secrets (`.env`, keys, certificates) and generates audit manifests. |
| `code_modification_agent.py` | Applies AST-validated, function-scoped code changes with atomic staging/rollback. |
| `repair_orchestrator.py` | Runs bounded code-modification and test cycles (up to `MAX_REPAIR_ATTEMPTS`). |
| `automated_test_runner.py` | Executes project test suites inside the isolated workspace. |
| `maintenance_reporting_agent.py` | Compiles comprehensive post-maintenance reports. |
| `email_response_agent.py` | Drafts outbound customer/stakeholder email responses. |
| `log_health_agent.py` | Gathers per-project logs and reports operational health status across all configured projects. |
| `repo_map.py` | Generates `REPO_MAP.md` via AST analysis for fast codebase navigation. |

### Data & RAG Preparation (`data_prep/`, `rag_prep/`)
* `data_prep/inspect_dataset.py` & `data_prep/check_splits.py` — Dataset inspection and split verification.
* `rag_prep/ingest_doc_rag.py` — Ingests training records into ChromaDB.
* `rag_prep/evaluate_rag.py`, `rag_prep/evaluate_retrieval_rag.py`, `rag_prep/evaluate_no_rag.py`, `rag_prep/compare_providers_rag.py` — Retrieval and provider benchmarking scripts.

---

## Setup & Installation

1. **Create and activate a virtual environment:**
   ```bash
   python -m venv .venv
   # Windows
   .venv\Scripts\activate
   # macOS / Linux
   source .venv/bin/activate
   ```

2. **Install dependencies:**
   ```bash
   # Runtime packages, bounded to compatible majors:
   pip install -r requirements.txt

   # Add the test runner for development:
   pip install -r requirements-dev.txt

   # Reproducible, fully pinned set (runtime + tests):
   pip install -r requirements.lock.txt
   ```
   `requirements.txt` lists only the direct runtime dependencies; `requirements.lock.txt` is the
   resolved transitive closure at known-good versions. Regenerate both after changing a dependency.

3. **Set environment variables:**
   ```bash
   # Windows (PowerShell)
   $env:OPENAI_API_KEY="your-openai-key"
   $env:GEMINI_API_KEY="your-gemini-key"

   # Optional model overrides
   $env:OPENAI_MODEL="gpt-4.1-mini-2025-04-14"
   $env:GEMINI_MODEL="gemini-3.8-flash"

   # Log-health report recipients (or put these in .env, which is git-ignored)
   $env:REPORT_EMAIL_TO="team@example.com"
   $env:REPORT_EMAIL_BCC=""
   ```

4. **Ingest RAG training data (if using retrieval):**
   ```bash
   python rag_prep/ingest_doc_rag.py
   ```

---

## Using Workflow Studio (Desktop GUI)

Launch the application from the repository root:

```bash
python workflow_studio.py
```

### Top Action Bar
* **Workflow Selector:** Switch between **Email Triage (`email_workflow.py`)** and **Maintenance & Code Execution (`maintenance_workflow.py`)**.
* **Run Workflow:** Saves current settings to `workflow_ui_config.json` (git-ignored; copy `workflow_ui_config.example.json` to start) and runs the chosen workflow on a background `QThread`.
* **Check Log Health:** Collects logs per project and generates a health report in **Tab 4 (`4. Log Health`)**.
* **Reset Sample Email:** Restores the built-in sample email in the editor.

### Tabs Overview
1. **`1. Run & View`:** Select a date window (`Last 1 day`, `Last 3 days`, `Last 7 days`), click **Fetch Emails** to load messages from `email_reader.py`, pick an email from the dropdown, edit text if needed, run a workflow, and copy the drafted reply.
2. **`2. Config & Projects`:** Configure the LLM provider (`openai` or `gemini`), model IDs, `workspace_root`, and JSON definitions for `projects` and `logs_by_project`. Click **Save & Apply Config** to persist settings.
3. **`3. Full JSON Inspector`:** Inspect complete structured outputs (plans, evaluations, workspace results, health reports) or full error tracebacks.
4. **`4. Log Health`:** View per-project operational status (`HEALTHY`, `DEGRADED`, `CRITICAL`, `UNKNOWN`), summaries, key log signals, and recommended actions.

### Connecting Your Email Reader (`email_reader.py`)
Implement two functions in `email_reader.py`:
* `fetch_recent_emails(days: int = 1, max_items: int = 25) -> list[dict]` returning dictionaries with keys `"subject"`, `"sender"`, `"received"`, and `"body"`. *(If using `pywin32` COM inside the background worker thread, wrap calls with `pythoncom.CoInitialize()` and `pythoncom.CoUninitialize()`.)*
* `format_email_for_editor(msg: dict) -> str` returning a formatted email string for the editor pane.

---

## Updating `REPO_MAP.md` & Running Tests

### Regenerate `REPO_MAP.md`
```bash
python -c "from pathlib import Path; from repo_map import build_repo_map; build_repo_map(Path('.'), Path('REPO_MAP.md'))"
```

### Run Test Suites
```bash
# Full collectable suite (no live API calls)
python -m pytest -q --ignore=test_code_modification_real.py

# Adversarial & security gate tests
python -m unittest test_adversarial_maintenance_workflow.py
pytest test_code_modification_security.py

# Component & orchestrator checks
python -c "import test_codebase_intelligence_agent as t; t.main()"
python -c "import test_isolated_workspace_manager as t; t.main()"
python -c "import test_automated_test_runner as t; t.main()"
python -c "import test_code_modification_agent as t; t.main()"
python -c "import test_repair_orchestrator as t; t.main()"
```

### Live end-to-end check
```bash
# Real API calls for every integration; sends one email unless --no-email
python e2e_smoke.py
python e2e_smoke.py --no-email --no-maintenance
```