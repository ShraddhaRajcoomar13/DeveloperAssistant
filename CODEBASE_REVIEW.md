# Codebase Review — Email Triage & Automated Maintenance Platform

**Review date:** 2026-12-08 (updated after the live end-to-end run)
**Scope:** the Python source in this directory (excludes `.venv/`, `__pycache__/`, `.pytest_cache/`, and the binary contents of `embeddings/chroma_db`)
**Repository state:** git repository (history started 2026-12-07); `.gitignore` present; no `pyproject.toml`; dependency pins live in `requirements.lock.txt`.

---

## 1. Executive summary

This is a Python desktop platform that combines:

1. **Email triage** — read Office 365 mail via Microsoft Graph, classify intent with RAG (ChromaDB examples), match it to a registered project, investigate logs, and draft a reply.
2. **Gated software maintenance** — investigate the codebase, produce a maintenance plan, have it independently evaluated, require human approval, then apply AST-scoped changes in an isolated workspace and run tests/repair cycles.
3. **Proactive log-health reporting** (newest area) — assess per-project logs with an LLM, render a structured PDF, and email it on a schedule.
4. **Desktop control centre** — a PySide6 app (`workflow_studio.py`) that runs the two workflows, fetches mail, shows JSON output, and displays log health.

The design intent is strong: approval is enforced in three independent layers, code changes are function-scoped and structurally validated, workspaces exclude secrets, and writes are atomic with rollback. Most current problems are **integration and operational issues**, not flaws in the core safety mechanism.

The system is **green on tests** (68 passed, 0 failed) and verified **end to end against the live environment**: production API, mailbox read, RAG retrieval, both workflows, log-health PDF, email delivery and the offscreen desktop UI all pass (`e2e_smoke.py`, 10/10 stages). Remaining work is narrow: full Gemini parity for maintenance reasoning agents (deliberate scope choice) and key rotation (the one item that cannot be fixed in code).

---

## 2. Runtime architecture

### 2.1 Email triage flow

```
workflow_studio.py (PySide6, QThread workers)
 └─ email_workflow.process_email()
     ├─ retrieve_context_rag.retrieve_similar_emails()   # ChromaDB
     ├─ email_classifier_rag.classify_with_openai()
     ├─ project_matching_agent.match_projects()
     ├─ log_investigation_agent.investigate_issue()
     └─ email_response_agent.draft_email_response()      # draft only
```

### 2.2 Maintenance flow

```
maintenance_workflow.process_maintenance_email()
 ├─ retrieve/classify/match
 ├─ logs: server_log_collector + ProductionAPIClient (remote) or on-disk (local)
 ├─ log_investigation_agent
 ├─ codebase_intelligence_agent (recursive REPO_MAP.md + inspect_source_file tool loop)
 ├─ maintenance_planning_agent
 ├─ plan_evaluation_agent             # APPROVE / REVISE / REJECT
 ├─ human approval gate               # QDialog callback or terminal input
 ├─ isolated_workspace_manager        # secret-excluding copy + SHA-256 manifest
 ├─ repair_orchestrator               # up to 3 repair attempts
 │   ├─ code_modification_agent       # AST function-scope validation, atomic writes, rollback
 │   └─ automated_test_runner          # pytest in the workspace
 ├─ maintenance_reporting_agent
 └─ email_response_agent              # draft only
```

Remote projects (`project_id` set) are **read-only**: the workflow fetches logs/source through the Production File Access API, produces a plan, and skips workspace creation and code modification.

### 2.3 Log-health reporting flow (new)

```
log_health_reporter.py (CLI scheduler: --once, --interval-hours)
 ├─ project registry: config + optional projects_json_path + production API
 ├─ logs: static config or collect_project_logs_via_api -> format_for_agent
 ├─ log_health_agent.check_all_projects_health(provider)
 ├─ log_health_pdf.normalize_health_report / build_deterministic_summary / build_pdf_report
 └─ email_sender.send_report_email -> email_reader.send_email -> o365_send (Graph, PDF attached)
```

The reporter has now been run successfully twice (12:55 and 12:59 on 2026-12-07): it loaded 1 project from the
production API, fetched its logs, called OpenAI, wrote a PDF, and sent it through the Graph mailbox.

### 2.4 Mail read/send path

```
workflow_studio.py -> email_reader.fetch_recent_emails()
                         └─ o365_fetch (Graph, Mail.Read)

log_health_reporter._send_email -> email_sender.send_report_email()
                                     └─ email_reader.send_email() -> o365_send (Graph, Mail.Send)

email_reader.reply_to_email() -> o365_send._get_account() -> Graph reply
```

The GUI still only **fetches** mail and copies drafts. `send_email` / `reply_to_email` exist and the reporter is
now a real caller of `send_email`, so the documented "drafted, never sent automatically" posture holds for
email triage but **not** for scheduled log-health reports — those are sent automatically by design.

---

## 3. Module inventory

### Core workflows and UI

| File | Purpose |
|---|---|
| `workflow_studio.py` | PySide6 desktop app: run workflows, fetch email, approve plans, inspect JSON, log health. |
| `email_workflow.py` | Orchestrates classification, project matching, log investigation, reply drafting. |
| `maintenance_workflow.py` | Full maintenance pipeline with evaluation, human gate, workspace, repair, reporting. |
| `email_reader.py` | Adapter over Graph: read, format, send, reply from the agent mailbox. |

### Agents

| File | Purpose |
|---|---|
| `email_classifier_rag.py` | Intent classification with OpenAI/Gemini and RAG examples. |
| `retrieve_context_rag.py` | ChromaDB query for similar historical emails. |
| `project_matching_agent.py` | Matches email to registered projects (OpenAI). |
| `log_investigation_agent.py` | Correlates email symptoms with project logs. |
| `codebase_intelligence_agent.py` | Recursive repository discovery with a source-inspection tool loop. |
| `maintenance_planning_agent.py` | Produces a structured maintenance plan. |
| `plan_evaluation_agent.py` | Independent plan review (APPROVE / REVISE / REJECT). |
| `maintenance_reporting_agent.py` | Compiles the post-maintenance report. |
| `email_response_agent.py` | Drafts the outbound reply (OpenAI or Gemini). |
| `log_health_agent.py` | Assesses per-project operational health. |

### Execution safety

| File | Purpose |
|---|---|
| `isolated_workspace_manager.py` | Sanitised project copy with secret exclusion and audit manifest. |
| `code_modification_agent.py` | AST-validated, function-scoped code modification with atomic staging/rollback. |
| `repair_orchestrator.py` | Bounded modify/test/repair cycle (max 3 repairs). |
| `automated_test_runner.py` | Runs pytest inside the isolated workspace. |

### Mail and remote access

| File | Purpose |
|---|---|
| `o365_fetch.py` | Microsoft Graph mail reader (read-only, locked). |
| `o365_send.py` | Minimal Graph sender. |
| `email_sender.py` | Thin report adapter: hands message + PDF to `email_reader.send_email` and raises on failure. |
| `production_api_client.py` | Read-only client for the Production File Access API. |
| `project_access.py` | Uniform local/remote project access abstraction. |
| `project_registry_client.py` | Converts `/projects` payload into the workflow registry shape. |
| `server_log_collector.py` | Fetches logs, grouped errors and dependency health for a remote project. |

### Reporting (new)

| File | Purpose |
|---|---|
| `log_health_pdf.py` | Normalises health-agent output and builds a styled PDF with ReportLab. |
| `log_health_reporter.py` | Scheduled cycle: collect logs, assess, build PDF, hand to `email_sender`, keep state. |
| `log_health_reporter_config.json` | Reporter configuration (env-indirected secrets, real recipients, `bcc`). |

### Data, RAG and tooling

| File | Purpose |
|---|---|
| `repo_map.py` | Generates `REPO_MAP.md` via AST analysis. |
| `rag_maintenance.py` | Dedupe/backup/rebuild/evaluate/promote or roll back the RAG index. |
| `data_prep/` | Dataset inspection and split verification. |
| `rag_prep/` | Index ingestion and RAG/provider evaluation scripts. |
| `depreciated_fine_tuning/`, `not_used_local_LLM/` | Retired / unused experiments. |
| `train.jsonl`, `validation.jsonl`, `test.jsonl` | Labelled email classification data. |
| `embeddings/chroma_db` | Persisted ChromaDB collection `email_classification`. |

### Documents and tests

| File | Purpose |
|---|---|
| `repository_readme.md` | Setup and usage documentation. |
| `REPO_MAP.md`, `HELPME.md` | Generated repository map plus a short pointer to it. |
| `rag_system_update_maintenance_guide.md` | RAG maintenance runbook. |
| `test_*.py` | 68 pytest-collected tests (including `test_email_sender.py`, `test_log_health_pdf.py`, `test_provider_routing.py`, `test_repo_map_and_config.py`, `test_requirements.py`) plus many script-style `main()` checks. |
| `e2e_smoke.py` | Manual live end-to-end check (not collected by pytest); writes `e2e_smoke.log`. |
| `requirements.txt`, `requirements-dev.txt`, `requirements.lock.txt` | Direct runtime deps, test deps, and the pinned transitive closure. |

---

## 4. Safety model (what works well)

- **Approval chain:** evaluator decision → explicit `implementation_allowed` → human approval. Only boolean `True` passes; invalid callback results block. Enforced again inside the workspace manager, code modifier, and repair orchestrator.
- **Code change scope:** only `.py` files; only approved function bodies may change; structural AST fingerprints protect signatures, decorators, classes, module statements and imports; new imports are rejected; path traversal/symlinks rejected; temp-file staging with pre-commit re-hashing, post-write verification and rollback.
- **Workspace isolation:** secrets (`.env`, keys, certs), VCS data, caches, virtualenvs, symlinks and generated directories are excluded; source/workspace overlap is rejected; existing workspaces are not overwritten; a manifest records hashes of copied files.
- **Untrusted input:** every agent instruction set treats email/log/source content as data, not instructions.
- **No deployment:** reports explicitly distinguish isolated testing from production deployment.

---

## 5. Change log since the previous review

| Change | Detail | Assessment |
|---|---|---|
| Added `o365_send.py` | Minimal Graph sender with attachments. | Works (token default fixed). |
| Added `log_health_reporter.py`, `log_health_pdf.py`, config | Scheduled PDF health reporting. | Now runs end-to-end; PDF mapping fixed. |
| Rewrote `email_reader.py` | Now reads **and** sends/replies; adds a lock. | Sound; GUI still only drafts. |
| Deleted `o365_mail_lib.py` | 33 KB unused duplicate mail library. | ✅ Removes a competing mail stack. |
| Modified `o365_fetch.py`, `o365_send.py` | Token resolution: argument → `O365_TOKEN_FILE` → `EMAIL_TOKEN_FILE`, with clear errors. | ✅ Fixed (was a `PermissionError`). |
| **Added `email_sender.py`** | Report sender (SMTP / module / auto). | ⚠️ Only the O365 branch was reachable; fixed below. |
| **Rewired `log_health_reporter.py`** | SMTP code removed; `_send_email` now delegates to `email_sender`. | Delivery works (7.3). |
| **Removed SMTP support** | `email_sender` reduced to an O365 seam; SMTP/module dispatch, imports and config keys deleted; failures now raise and `--once` exits 1. | ✅ Fixes findings 6, 17, 18 and the SMTP parts of 14/15. |
| **Added `test_email_sender.py`** | Two mocked tests: kwargs forwarding and failure propagation. | ✅ 2 passed. |
| **Updated reporter config** | Real recipients (work address + Gmail bcc), empty static project/log lists. | ✅ Placeholder address gone; project source is now the production API. |
| **Ran the reporter** | Two `--once` cycles at 12:55 and 12:59; PDFs in `log_health_reports/`, emails accepted by Graph. | ✅ Confirms the monitoring path works. |
| **Fixed PDF field mapping** | `key_signals` → issues, `recommended_action` → recommendations; no-op placeholders filtered; `_drop_no_action` helper added. | ✅ Findings/actions now appear in the PDF. |
| **Added `reportlab`** | Listed in `requirements.txt` after `regex`. | ✅ Fresh installs can build the PDF. |
| **Fixed stale remote tests** | Mock `get_file_text` instead of `get_file`; assert the real call path. | ✅ Full suite green. |
| **Added `test_log_health_pdf.py`** | 5 tests: mapping, placeholder filter, canonical fields, summary action, PDF smoke. | ✅ |
| **Added `.gitignore`** | Secrets, Python caches, runtime output, workspaces, embeddings, OS/editor. | ✅ Protects the first `git init`; keys still need rotation. |
| **Deleted artifacts** | `dummy.pdf`, `maintenance_workspace/sttt/.env`. | ✅ |
| **Fixed pytest exit code 5** | `{0, 5}` now passes; result carries `no_tests`. | ✅ No-test projects stop burning repair attempts. |
| **Fixed RAG script resolution** | `_resolve_script` falls back to `rag_prep/`; `--scripts-dir` option. | ✅ `python rag_maintenance.py` can run. |
| **Added `max_bytes` to local access** | `LocalProjectAccess.read_source_file` enforces the size limit. | ✅ Matches the remote client. |
| **Wrapped endpoint explorers in `main()`** | `test_production_api.py` / `test_production_endpoints.py` no longer call the live API at import; stale `sttt_etl` id replaced. | ✅ Fixes a collection-breaking defect (§6.10). |
| **Remote projects use their own `REPO_MAP.md`** | `RemoteProjectAccess.read_repository_map` fetches `REPO_MAP.md` via `/file`, falling back to the generated summary/file list only when absent. | ✅ The agent now gets the real Sections 1–3 map (§6.11). |
| **Fixed empty-registry matching** | `match_projects` returns `no_match` instead of raising when the project list is empty. | ✅ Workflows now produce their existing `no_project_match` result. |
| **Fixed GUI maintenance parsing** | Shared formatters read `email_category` / `email_responses`; status badge reflects the workflow outcome. | ✅ Maintenance runs show the draft reply, not raw JSON (§6.12). |
| **Added provider dispatch** | `classify_email(provider=...)` routes to OpenAI or Gemini; both workflows and the GUI thread the provider through classification and drafting. | ✅ The dropdown now drives every user-visible LLM output (§7.11). |
| **Fixed mail/auth docs** | `o365_fetch.py`, `o365_send.py` and `email_reader.py` no longer reference the nonexistent `o365_mail.py`; they describe creating the token externally. | ✅ Finding 8 closed. |
| **Fixed docs/config drift** | `REPO_MAP.md` regenerated; `HELPME.md` reduced to a pointer; `DEFAULT_CONFIG` no longer points at missing paths; `log_health_reporter_config.example.json` added. | ✅ Finding 14 closed. |
| **Fixed hygiene items** | Duplicate/unused imports removed; `repo_map.py` scopes `SKIP_DIRS` to the root-relative path; redundant `except` simplified. | ✅ Finding 15's code items closed. |
| **Split dependency files** | `requirements.txt` now lists 9 bounded direct dependencies; `requirements-dev.txt` adds pytest; `requirements.lock.txt` pins the 115-package closure. | ✅ Full `pip freeze` (172 lines incl. torch/OCR stack) replaced; finding 15 closed. |
| **Added a live E2E smoke test** | `e2e_smoke.py` exercises the production API, mailbox, RAG, both workflows, PDF, email delivery and the offscreen UI. | ✅ 10/10 stages pass (§6.15). |
| **Scrubbed the work address** | History identity rewritten; reporter recipients moved to `.env` (`env:` references); examples/docs sanitised. | ✅ No real mailbox in tracked files or commit metadata (§6.16). |
| **Removed company/person references** | Company mailbox placeholders, the token folder name, maintainer names, and people names/emails in the training corpus replaced; history rewritten again. | ✅ Tracked content and history are neutral (§6.17). |
| **Fixed triage with API projects** | `process_email` now strips the non-serialisable `access` object from project metadata before log investigation. | ✅ Triage no longer raises `TypeError` for every API-loaded project (§7.22). |

---

## 6. Verification

### 6.1 Test suite

Command (live-API script test excluded):

```
.\.venv\Scripts\python.exe -m pytest -q --ignore=test_code_modification_real.py
```

Result (2026-12-08, after the end-to-end run):

```
68 passed, 1 warning in 157s
```

**68 tests are collected by pytest.** Most remaining `test_*.py` files are script-style with `main()` and call live OpenAI endpoints, so they are not part of this run.

The two previously failing tests in `test_remote_investigation_flow.py` were stale mocks, now fixed:

- `test_remote_read_source_file_enforces_size_limit` now stubs `get_file_text` (the method `RemoteProjectAccess.read_source_file` actually calls) with oversized content, so the size guard fires.
- `test_investigate_codebase_accepts_remote_project` now asserts `api.get_file_text.called` instead of the unused `get_file`.

Ten tests were added in the Tier 1 pass: `test_local_project_access.py` (4), `test_rag_maintenance_paths.py` (4), and two pytest cases in `test_automated_test_runner.py` (exit code 5, real failure). Four more cover remote map selection (§6.11), and ten cover Tier 2 (`test_project_matching_empty.py`, `test_workflow_result_formatting.py`, §6.12). The suite no longer depends on import order or on the live production API being up — see §6.10.

### 6.2 New modules

- `py_compile` and import of `o365_fetch`, `o365_send`, `email_reader`, `email_sender`, `log_health_reporter`, `log_health_pdf`: **OK**.
- PDF rendering with synthetic data: **OK**.
- The reporter has now been executed end-to-end by the maintainer (see 6.5); `log_health_reports/`, `log_health_reporter.log`, `log_health_state.json` and three PDFs exist.
- No references remain to the deleted `o365_mail_lib`.

### 6.3 Reproduced defect — empty token default (fixed 2026-12-07, see §7.2)

```
fetch default token path: ...\email_classification\mailbox_tokens
fetch default account: PermissionError - [Errno 13] Permission denied: '...\mailbox_tokens'
send default account:  PermissionError - [Errno 13] Permission denied: '...\mailbox_tokens'
```

Cause: `Path("")` becomes `Path(".")`, so `token_dir / Path("")` resolves to the `mailbox_tokens` directory, and the O365 backend tries to open the directory as the token file. The app path is unaffected because `email_reader.py:33` always passes an explicit `TOKEN_FILE` (`EMAIL_TOKEN_FILE`, which exists).

### 6.4 Reproduced defect — PDF drops actionable fields

Input shaped like the real `log_health_agent` output:

```json
{"provider":"openai","projects":{"P1":{"status":"DEGRADED","summary":"Errors rising.",
 "key_signals":["500s on /orders"],"recommended_action":"Restart worker"}}}
```

Normalised result (before the fix):

```
status: WARNING
issues: []
recommendations: []
```

The PDF therefore contained a badge and a summary line but no key findings or recommended actions.

**Confirmed against the delivered reports.** Extracting the text of `log_health_reports/log_health_20261207_125911.pdf` yields the title, status, metadata, executive summary and project summary — there is no "Key findings" or "Recommended actions" section, because `log_health_pdf.py:459-466` only emits them when the corresponding list is non-empty.

**Fixed 2026-12-07** — see §7.1 and §6.9.

### 6.5 Live reporter run (maintainer, 2026-12-07)

From `log_health_reporter.log`:

```
12:55:02 Loaded 1 project(s) from production API.
12:55:03 Fetched logs for STTT ETL (complete=True)
12:55:11 PDF written: ...\log_health_reports\log_health_20261207_125502.pdf
12:55:12 Email sent: '[Log Health] 2026-12-07 — HEALTHY — 1 project(s)'
12:55:12 Email sent to ['<work address>']
```

A second cycle at 12:59 repeated the same sequence. The production API, OpenAI, PDF builder and Graph send all
worked. The generated PDFs are 3,091 and 3,094 bytes.

A third run at 13:38 (scheduler mode, after the SMTP and PDF-mapping fixes) also completed:

```
13:38:24 Fetched logs for STTT ETL (complete=True)
13:38:31 PDF written: ...\log_health_reports\log_health_20261207_133823.pdf
13:38:32 Email sent: '[Log Health] 2026-12-07 - HEALTHY - 1 project(s)'
13:38:32 Cycle finished: {'status': 'completed', 'overall': 'HEALTHY', 'projects': 1, 'email': 'sent', ...}
```

That PDF is 3,108 bytes and, being HEALTHY with no key signals, legitimately has no findings/actions sections.

### 6.6 Reproduced defect — send failures were invisible (fixed 2026-12-07)

`o365_send.send_email` returns `False` on failure (it catches and logs the exception).
`email_sender.send_report_email` used to call `email_reader.send_email(...)` and then unconditionally `return`,
discarding the boolean. Verified at the time by monkeypatching the adapter to return `False`:

```
_send_email returned normally despite adapter returning False
adapter calls: 1
```

`log_health_reporter.run_once` therefore recorded `"email": "sent"` and logged "Email sent", and `main --once`
exited **0**. Fixed by making the adapter raise; see §7.17 and §6.8.

### 6.7 Dead code in `email_sender.send_report_email`

The maintainer's O365 block was inserted at the top of `send_report_email` followed by `return` (`email_sender.py:45-55`);
the original SMTP / module-dispatch implementation below it is unreachable, and the string that used to be its
docstring is now a no-op expression. Verified by calling with `config={"sender": "smtp", "smtp_host": ""}` — it still
went to the O365 adapter instead of raising the SMTP configuration error. **Resolved 2026-12-07:** the dead block was
deleted; `email_sender.py` is now a 33-line O365 adapter.

### 6.8 Verification after SMTP removal (2026-12-07)

- `py_compile` of `email_sender.py`, `log_health_reporter.py`, `test_email_sender.py`: **OK**.
- `pytest -q test_email_sender.py`: **2 passed** (kwargs forwarding, `RuntimeError` on `False`).
- `pytest -q --collect-only`: **37 tests collected**, no import/collection errors (was 22 when this review started).
- Exit-code check with a stubbed `run_once`:

  ```
  {"status":"completed","email":"sent"}          -> 0
  {"status":"completed","email":"failed: boom"}  -> 1
  {"status":"no_projects","count":0}             -> 1
  ```

- `grep` for `smtp|MIME|sender_module|from_address` in `email_sender.py`, `log_health_reporter.py` and the
  reporter config: only the new docstring sentence "needs no SMTP settings" remains.
- No live email was sent by the reviewer; the transport call is covered by the mocked test.

### 6.9 Verification after the PDF mapping fix (2026-12-07)

- `py_compile` of `log_health_pdf.py`, `test_log_health_pdf.py`, `test_remote_investigation_flow.py`: **OK**.
- `pytest -q test_log_health_pdf.py test_remote_investigation_flow.py test_email_sender.py`: **11 passed**.
- Full suite at that point: **27 passed, 1 warning in 154s** (now 37 — see §6.10).
- Rendered a PDF from the real agent payload shape and extracted its text:

  ```
  issues: ['500s on /orders']
  recommendations: ['Restart worker']
  'Key findings': True
  'Recommended actions': True
  '500s on /orders': True
  'Restart worker': True
  'Top actions': True
  ```

  (The last one is the executive summary, which now lists the top action instead of saying none were returned.)

- `reportlab` added to `requirements.txt`; `pip install -r requirements.txt` will now provide it.

### 6.10 Verification after the Tier 1 pass (2026-12-07)

- `py_compile` of `automated_test_runner.py`, `project_access.py`, `codebase_intelligence_agent.py`, `rag_maintenance.py` and the new tests: **OK**.
- `pytest -q test_automated_test_runner.py test_local_project_access.py test_rag_maintenance_paths.py test_remote_investigation_flow.py`: **14 passed**.
- Full suite: **37 passed, 1 warning in 148s**.
- `python rag_maintenance.py --help` shows the new `--scripts-dir` option; `_resolve_script` finds `rag_prep/` scripts (covered by 4 tests).
- `.gitignore` written; `dummy.pdf` and `maintenance_workspace/sttt/.env` deleted.

**Collection defect found and fixed during this pass.** The full suite initially failed at collection with
`test_production_endpoints.py:6: ValueError: PRODUCTION_API_KEY is not set`, and when run alongside a module that
calls `load_dotenv()` it failed with `ProductionAPIError`. Both endpoint scripts executed live API calls at import
time, and `test_production_endpoints.py` hardcoded `project_id = "sttt_etl"`, which no longer exists (the registry
now exposes `sttt`). They also only worked in a full run because an unrelated module happened to call
`load_dotenv()` first. Both scripts now do their work inside `main()`, so pytest collects nothing from them and
the suite no longer depends on import order or a live API.

### 6.11 Verification after remote `REPO_MAP.md` support (2026-12-07)

- `py_compile` of `project_access.py`, `test_remote_investigation_flow.py`: **OK**.
- `pytest -q test_remote_investigation_flow.py test_local_project_access.py`: **12 passed**.
- Full suite: **41 passed, 1 warning in 145s**.
- Live check against the production API for `sttt`:

  ```
  GET /projects/sttt/files -> ['REPO_MAP.md', 'STTT ETL Script.py']
  RemoteProjectAccess(api, "sttt").read_repository_map() ->
    chars: 4922
    first line: # Repository Discovery Map
    has Section 1: True
    has Section 2: True
    generated fallback: False
  ```

  Before the change the same call returned a two-item file list headed
  `# Remote Repository: sttt`.

### 6.12 Verification after the Tier 2 fixes (2026-12-08)

- `py_compile` of `workflow_studio.py`, `project_matching_agent.py` and the two new test modules: **OK**.
- `pytest -q test_project_matching_empty.py test_workflow_result_formatting.py`: **10 passed**.
- Full suite: **51 passed, 1 warning in 157s**.
- Covered behaviour:
  - empty/None registry returns `{"matched_projects": [], "project_details": {}, "status": "no_match"}` without
    constructing an OpenAI client;
  - maintenance results render `email_category`, project names and one draft block per project;
  - triage rendering is unchanged;
  - `no_project_match` shows the workflow's reason instead of a JSON dump;
  - unknown result shapes still fall back to JSON.

### 6.13 Verification after Option A/C (2026-12-08)

- `py_compile` of `email_classifier_rag.py`, `email_workflow.py`, `maintenance_workflow.py`, `workflow_studio.py`,
  `repo_map.py`, `log_health_reporter.py` and the new tests: **OK**.
- `pytest -q test_provider_routing.py test_adversarial_maintenance_workflow.py`: **11 passed**.
- `pytest -q test_repo_map_and_config.py test_provider_routing.py`: **10 passed**.
- Full suite: **61 passed, 1 warning in 163s**.
- Live call through the new dispatcher:

  ```
  classify_email("Subject: STTT ETL failed overnight...", use_rag=False, provider="gemini")
  provider: Gemini
  model: gemini-3.8-flash
  category: ETL_Job_Failure
  ```

- `REPO_MAP.md` regenerated (test files such as `test_provider_routing.py` are indexed; `.venv` is not).
- Triage tested with `provider="gemini"` (mocked): classification and drafting both receive the provider; the
  maintenance workflow passes it to classification.

### 6.14 Verification after the dependency split (2026-12-08)

- `pytest -q test_requirements.py`: **5 passed**.
- Full suite: **66 passed, 1 warning in 159s**.
- `pip install --dry-run -r requirements.lock.txt`: every one of the 115 pins is already satisfied.
- `pip check`: **No broken requirements found.**
- Dependency count: 172 free-floating packages → **9 direct runtime + 1 dev + 115 pinned transitive**.
- Direct-import audit (AST/regex over every tracked `.py`): `openai`, `google-genai`, `python-dotenv`, `chromadb`,
  `requests`, `reportlab`, `O365`, `PySide6`, `scikit-learn` (used only by `rag_prep/evaluate_no_rag.py`) and
  `pytest`. `torch` is imported only by `not_used_local_LLM/test_torch.py`; nothing imports the OCR/`transformers`
  stack.

### 6.15 Live end-to-end run (2026-12-08)

Command:

```
.\.venv\Scripts\python.exe e2e_smoke.py
```

Result: **10 passed, 0 failed, 0 skipped in 118s.**

| Stage | Live evidence |
|---|---|
| Environment | `.env` complete; production API `{"status":"ok"}`; 14 projects |
| Imports | every platform module imports; `email_agent_action.py` is prose, detected and skipped |
| Production API | `sttt`: 4 files; real `REPO_MAP.md` (4,922 chars); logs 3,005 chars, `complete=True` |
| RAG retrieval | 3 similar emails from ChromaDB |
| Mailbox read | 3 recent messages fetched through Graph |
| Triage workflow | `ETL_Job_Failure` → matched `sttt` → 909-char draft, 4 OpenAI calls, 26s |
| Maintenance workflow | matched `sttt`, remote read-only investigation, plan + evaluation + report, 1 draft, 72s |
| Log health + PDF | `HEALTHY`, 3,249-byte PDF rendered |
| Mail send | real email to the configured work address with the PDF attached |
| Desktop UI | offscreen `WorkflowStudio` builds; triage and maintenance results render |

The run found one production bug: `load_workflow_projects` attaches a `RemoteProjectAccess` object to every project,
and triage passed that dict straight to `json.dumps` in the log-investigation agent, so **every API-loaded project
crashed triage**. Fixed in `email_workflow` (strip `access`, §7.22) and covered by `test_email_workflow_contract.py`.

The smoke script performs a real email send; use `--no-email` (or `--no-maintenance`) to skip side-effecting or slow
stages. It is not collected by pytest.

### 6.16 Identity and recipient scrub (2026-12-08)

The repository is shared, so the author's work mailbox must not appear in git history or in tracked files.

- **Commit identity:** rewritten for all commits with `git filter-branch --env-filter`; author/committer name is
  unchanged and the address is now the personal one. Commit hashes therefore changed — any earlier clone must be
  re-cloned or reset.
- **Reporter recipients:** `log_health_reporter_config.json` now references `env:REPORT_EMAIL_TO` and
  `env:REPORT_EMAIL_BCC`; the real values live in `.env` (git-ignored). `_resolve_env` drops empty list entries so a
  missing variable can never become an invalid recipient.
- **Examples and docs:** `e2e_smoke.py` requires `E2E_EMAIL_TO` (or `REPORT_EMAIL_TO`) instead of defaulting to a real
  address; `test_repo_map_and_config.py` asserts the example config only contains `@example.com`; review/README text
  no longer prints the work address or token filename.
- **Token folder:** placeholders and the default token folder were renamed (`mailbox_tokens/` → `mailbox_tokens/`,
  token file → `token.json`); the local token was renamed to match and `.env` updated.
- **Machine paths:** `workflow_ui_config.json` now uses a relative `workspace_root`, and `test_maintenance_workflow.py`
  derives its paths from `Path(__file__)` and only runs inside `main()` (it previously ran a live workflow at import).

### 6.17 Company and people references removed (2026-12-08)

A second, broader scrub removed every company mailbox and person reference from tracked content:

- `@example.com` → `@example.com`; `mailbox_tokens/` → `mailbox_tokens/`; token file → `token.json`.
- `the maintainer` → second person or "the maintainer" in the guide and the API client docstring; `MRE price list` →
  "MRE price list"; the old `User` path in the maintenance script → a relative path.
- The training corpus was sanitised: `data_prep/…Training_Dataset.xlsx` (466 cells) and
  `train.jsonl` / `test.jsonl` / `rag_prep/rag_evaluation_results.csv`. Sender names became `User01`–`User15`,
  addresses became `userNN@example.com`, and `@example.com` became `@example.com`. Non-person senders such
  as "Automated Monitor" were left alone.
- Git history was rewritten again with a tree filter, and the sanitised workbook bytes replace the original in every
  commit. The reflog and old objects were purged.

Remaining local-only references: `.env` holds the real report recipient, and the OAuth token stores the signed-in
account. Both are untracked and git-ignored; removing them requires re-authenticating with a different mailbox.

---

## 7. Findings

Severity: **P1** = broken feature or correctness risk; **P2** = will bite in normal use; **P3** = hygiene.

| # | Severity | Status | Finding |
|---|---|---|---|
| 1 | P1 | ✅ Fixed | PDF dropped `key_signals` / `recommended_action`; both now map to findings/actions (verified in rendered PDF). |
| 2 | P1 | ✅ Fixed | New: empty token default breaks direct `o365_fetch` / `o365_send` calls. |
| 3 | P1 | ✅ Fixed | Reporter could not send as configured. Now sends via Graph to real recipients (live-verified). |
| 4 | P1 | ✅ Fixed | `.gitignore` added; `maintenance_workspace/sttt/.env` deleted. **Key rotation still required (user).** |
| 5 | P2 | ✅ Fixed | `reportlab` added to `requirements.txt`. |
| 6 | P2 | ✅ Fixed | Email MIME structure and HTML escaping — SMTP branch removed. |
| 7 | P2 | ✅ Fixed | Pytest exit code 5 is now passing; result carries `no_tests`. |
| 8 | P2 | ✅ Fixed | Auth docs no longer reference the nonexistent `o365_mail.py`; they describe the real token requirement. |
| 9 | P2 | ✅ Fixed | `_resolve_script` falls back to `rag_prep/`; `--scripts-dir` added. |
| 10 | P2 | ✅ Fixed | `LocalProjectAccess.read_source_file(max_bytes=...)` enforces the limit. |
| 11 | P2 | ✅ Fixed (scoped) | Provider now drives triage classification, drafting and log health; maintenance reasoning agents remain OpenAI by design (§7.11). |
| 12 | P3 | ✅ Fixed | GUI reads `email_category` / `email_responses`; status badge reflects the outcome. |
| 13 | P3 | ✅ Fixed | Empty registry returns `no_match` instead of raising. |
| 14 | P3 | ✅ Fixed | `REPO_MAP.md` regenerated; `HELPME.md` is now a pointer; `DEFAULT_CONFIG` fixed; example reporter config added. |
| 15 | P3 | ✅ Fixed | Imports cleaned; `repo_map` scoping fixed; `requirements.txt` split into 9 bounded direct deps, a dev file and a 115-pin lockfile. |
| 16 | P3 | ✅ Fixed | Dead `o365_mail_lib.py` removed. |
| 17 | P1 | ✅ Fixed | Send failures were invisible. Adapter now raises; `--once` exits 1 when email did not send. |
| 18 | P2 | ✅ Fixed | `email_sender` unreachable code removed; it is now a thin O365 adapter. |
| 19 | P3 | ✅ Fixed | `dummy.pdf` deleted; runtime artifacts ignored by `.gitignore`. |
| 20 | P2 | ✅ Fixed | Endpoint scripts ran live API calls at import and broke pytest collection. |
| 21 | P2 | ✅ Fixed | Remote projects ignored their real `REPO_MAP.md`; now fetched via `/file` with a generated fallback. |
| 22 | P1 | ✅ Fixed | Triage crashed for every API-loaded project: `access` object was not JSON serialisable. |
| 23 | P3 | Open | `email_agent_action.py` is a prose note, not Python; rename to `.md` or delete. |
| 24 | P2 | ✅ Fixed | `test_maintenance_workflow.py` hard-coded another user's path and ran a live workflow at import time. |

### 7.1 P1 — PDF drops `key_signals` and `recommended_action` (fixed 2026-12-07)

`log_health_agent.check_all_projects_health` returns `status, summary, key_signals, recommended_action`, but `normalize_health_report` only looked for `issues/concerns/findings/...` and `recommendations/actions/...`, so the most actionable part of every report was empty.

Fixed in `log_health_pdf.normalize_health_report`:

- `"key_signals"` is now an issues candidate.
- `"recommended_action"` is now a recommendations candidate.
- `_drop_no_action` removes placeholders such as "None required." / "N/A".
- Canonical `issues`/`recommendations` payloads still work unchanged.

Side effect: `build_deterministic_summary` now emits "Top actions: …" for WARNING/CRITICAL projects. Verified in a rendered PDF (§6.9) and by `test_log_health_pdf.py`.

### 7.2 P1 — Empty token default

See §6.3. **Fixed on 2026-12-07.** Both modules now resolve the token name in the order
`token_file` argument → `O365_TOKEN_FILE` → `EMAIL_TOKEN_FILE`, and raise a configuration error
instead of building `Path("")`:

```python
name = (token_file or os.getenv("O365_TOKEN_FILE") or os.getenv("EMAIL_TOKEN_FILE") or "").strip()
if not name:
    raise EmailFetchError(...)   # RuntimeError in o365_send
```

The resolved path is also rejected if it is a directory, so the old `PermissionError` cannot recur.
`o365_fetch._token_location` was restructured so the directory check also covers absolute paths.

### 7.3 P1 — Reporter delivery (fixed 2026-12-07)

Originally the SMTP fields pointed at `env:LOG_HEALTH_SMTP_*` variables that did not exist and the recipient was
`ops-team@example.com`, so every cycle failed silently.

Fixed by adding `email_sender.py` and rewiring `log_health_reporter._send_email` to delegate to
`email_sender.send_report_email`, which currently calls `email_reader.send_email` (Graph) with the PDF attached.
`log_health_reporter_config.json` now targets real recipients (work address + Gmail bcc, read from `.env`).
Verified by two live runs on 2026-12-07 (§6.5).

Send failures are now propagated (§7.17), and the unused SMTP keys/config have been removed (§7.18).

### 7.4 P1 — Credentials in the working tree (fixed in code 2026-12-07)

| File | Size | Content | Action |
|---|---:|---|---|
| `.env` | 590 B | OpenAI, Gemini, O365 client id/secret, production API key | Still present — **rotate** |
| `mailbox_tokens/token.json` | 13,263 B | Live OAuth token | Still present — **revoke/reissue** |
| `maintenance_workspace/sttt/.env` | 956 B | Project secrets copied into the maintenance workspace | **Deleted** |

There is still no git repository, so ignore rules are inert until `git init`. `.gitignore` now exists and covers
secrets (`.env`, `.env.*`, `mailbox_tokens/`, key files), Python caches, `.venv/`, and runtime output
(`maintenance_workspace*/`, `log_health_reports/`, `log_health_state.json`, `*.log`, `dummy.pdf`, `embeddings/`).

**Still required (user-only):** rotate the OpenAI, Gemini and O365 secrets, the production API key, and the
OAuth refresh token. Deleting `.gitignore`-covered files does not un-expose values that were already on disk.

### 7.5 P2 — `reportlab` missing from `requirements.txt` (fixed 2026-12-07)

`log_health_pdf.py:279` imports ReportLab lazily. It was installed in this venv but absent from `requirements.txt`, so a fresh install would crash at PDF time. `reportlab` is now listed (alphabetically, after `regex`).

### 7.6 P2 — Email MIME and escaping (fixed 2026-12-07)

The SMTP branch was deleted, so the `MIMEMultipart("mixed")` sibling-parts bug and the unescaped HTML interpolation
no longer exist. The live path sends plain text through Graph, where no HTML is built at all.

### 7.7 P2 — Test runner treats "no tests" as failure (fixed 2026-12-07)

`automated_test_runner.run_tests` accepted only return code 0. Pytest returns **5** when no tests are collected, so
a project without tests was marked failed and burned all three repair attempts.

Fixed:

```python
PASSING_RETURN_CODES = {0, 5}
NO_TESTS_RETURN_CODE = 5
passed = process.returncode in PASSING_RETURN_CODES
no_tests = process.returncode == NO_TESTS_RETURN_CODE
```

The result dict now carries `"no_tests": True/False` (present in the timeout and error paths too, always `False`).
`repair_orchestrator` already branches on `status == "passed"`, so no change was needed there. Exit code 2
(interrupted) is still correctly treated as a failure. Covered by two new pytest cases in
`test_automated_test_runner.py`.

### 7.8 P2 — Mail/auth documentation is wrong (fixed 2026-12-08)

- Token defaults were already documented correctly: both docstrings say `O365_TOKEN_FILE` / `EMAIL_TOKEN_FILE` is
  required (fixed with §7.2).
- `o365_fetch.py`, `o365_send.py` and `email_reader.py` all instructed `python o365_mail.py ... auth`, but **no
  `o365_mail.py` exists anywhere under `BusinessMicroservices`** (and `o365_mail_lib.py` was deleted). The
  "account other than biteam" wording was also stale.

Fixed: all three docstrings now say the folder has no interactive auth helper, describe creating the token with the
O365 device-code flow, and explain where to save it (`mailbox_tokens/`) and which env var points at it. The 403 hint in
`o365_fetch.py` likewise says "recreate the token with Mail.Read" instead of naming the missing script. No code path
changed; tests are unaffected.

### 7.9 P2 — `rag_maintenance.py` default paths (fixed 2026-12-07)

`_run_script` resolved scripts against `base_dir`, but the default scripts (`ingest_doc_rag.py`,
`evaluate_retrieval_rag.py`, `evaluate_rag.py`, `evaluate_no_rag.py`) live in `rag_prep/`, so a bare
`python rag_maintenance.py` raised `FileNotFoundError`.

Fixed with `_resolve_script`:

- tries `base_dir / script_name` first (explicit paths still win),
- then `scripts_dir / script_name`, where `scripts_dir` defaults to `rag_prep/`,
- keeps `cwd=base_dir` so relative imports and data paths still work,
- raises a `FileNotFoundError` naming both searched directories.

A `--scripts-dir` CLI option (and `RAGMaintenanceManager(scripts_dir=...)`) overrides the fallback; `None` disables
it. Covered by `test_rag_maintenance_paths.py` (4 tests).

### 7.10 P2 — `LocalProjectAccess` signature mismatch (fixed 2026-12-07)

`codebase_intelligence_agent.read_source_file` calls `project_path.read_source_file(relative_path, max_bytes=...)`,
but `LocalProjectAccess.read_source_file` accepted no `max_bytes`, so wiring a local project through the access
object would raise `TypeError`.

Fixed: the signature is now `read_source_file(self, relative_path, max_bytes=None)`, which checks
`target.stat().st_size` and raises `ProjectAccessError` when the file exceeds the limit (message mirrors the remote
client: "… exceeded N bytes; refusing to truncate silently."). `None` keeps the previous unlimited behaviour, and
the agent's tool loop now catches `ProjectAccessError` alongside `OSError`/`ValueError` so an oversized file is
reported to the model instead of aborting the run. Covered by `test_local_project_access.py` (4 tests).

### 7.11 P2 — Provider setting is mostly cosmetic (fixed 2026-12-08, scoped)

Before: `email_response_agent` honoured `provider`, but classification, project matching, log investigation, planning,
evaluation, reporting and code modification all instantiated `OpenAI()`. The GUI also did not pass `provider` to
triage at all. Selecting Gemini therefore still classified and investigated with OpenAI.

Fixed the user-visible path:

- `email_classifier_rag.classify_email(email, examples, use_rag, provider="openai")` dispatches to
  `classify_with_openai` / `classify_with_gemini` (case-insensitive; unknown providers raise `ValueError`).
- `email_workflow.process_email` takes `provider` and passes it to classification and both `draft_email_response`
  calls (matched and no-match paths).
- `maintenance_workflow.process_maintenance_email` already took `provider`; its classification call now goes through
  the dispatcher instead of calling `classify_with_openai` directly.
- `WorkflowWorker.run` passes `self.provider` to `process_email`, and the provider combo has a tooltip stating what
  it covers.
- `test_adversarial_maintenance_workflow.py` patches `classify_email` instead of the old symbol.

Scope note: project matching, log investigation, codebase investigation, planning, evaluation, reporting and code
modification still call OpenAI. These are maintenance-reasoning agents, and `codebase_intelligence_agent` depends on
OpenAI's Responses API tool loop (`previous_response_id`), which would need a separate rewrite for Gemini. The
dropdown is now accurate for triage classification, reply drafting and log health; full parity remains a deliberate
follow-on project. Covered by `test_provider_routing.py` (6 tests) and a live Gemini classification (§6.13).

### 7.12 P3 — GUI does not understand maintenance results (fixed 2026-12-08)

`workflow_studio._on_workflow_finished` only read `category` and `email_response`, while the maintenance workflow
returns `email_category` and `email_responses`. Maintenance runs therefore showed `—` for the category and dumped
the entire JSON into the "draft reply" box.

Fixed with shared formatters (`format_workflow_category`, `format_matched_projects`, `format_draft`,
`format_workflow_draft`):

- category reads `category` → `email_category` → `classification.category`;
- matched projects render as names for both list-of-dicts and dict shapes;
- every entry in `email_responses` becomes its own `--- project ---` block with subject and body;
- triage's single `email_response` renders exactly as before;
- a `no_project_match` result shows the workflow `reason` instead of raw JSON;
- unrecognised shapes still fall back to JSON.

The status badge now follows the result: `FAILED` → error badge, `no_project_match` / `partially_completed` →
neutral badge, otherwise `COMPLETED`. Previously every non-exception run showed `COMPLETED`, including failed
project batches. Covered by `test_workflow_result_formatting.py` (8 tests).

### 7.13 P3 — Empty project list crashes matching (fixed 2026-12-08)

`project_matching_agent.match_projects` raised `ValueError("Project list cannot be empty.")`, so an empty registry
(or a UI config with no projects) aborted the workflow before it could produce the `no_project_match` result both
workflows already handle.

Fixed: an empty or missing registry now returns early with

```python
{"matched_projects": [], "project_details": {}, "status": "no_match"}
```

without constructing an OpenAI client. Covered by `test_project_matching_empty.py` (2 tests, which also assert no
model client is created).

### 7.14 P3 — Generated docs and config drift (fixed 2026-12-08)

- `REPO_MAP.md` was generated before the new modules existed and `HELPME.md` was a stale, smaller duplicate (51183 vs
  74189 bytes, different hashes).

  Fixed: `REPO_MAP.md` is regenerated from the current source, and `HELPME.md` is now a short pointer to it (how to
  read the three sections, how to regenerate) rather than a second copy that can drift.
- `workflow_ui_config.json` used to pair project `"STTT ETL"` with `logs_by_project["Supplier_ETL"]`. It now lists
  registry ids (`sttt`, `sttt_delete`, …) and an empty `logs_by_project`, because logs are fetched from the production
  API. The stale import-time `DEFAULT_CONFIG` sample was the real hazard and is fixed below.
- `DEFAULT_CONFIG` in `workflow_studio.py` pointed at `./maintenance_workspaces` (plural) and a nonexistent
  `./sample_projects/Supplier_ETL`. Fixed to `./maintenance_workspace` with empty project/log maps, which is safe now
  that empty registries return `no_project_match` (§7.13).
- The reporter's config error told users to copy `log_health_reporter_config.example.json`, which did not exist.
  Added a sanitised example (placeholder recipients, no personal addresses). The real config keeps the live
  recipients and is untouched apart from being listed in `.gitignore`-adjacent docs.
- `format_health_report_text` is unused in `log_health_reporter.py`, and `except (ProductionAPIError, Exception)` is
  redundant; the latter is now `except Exception`.

Covered by `test_repo_map_and_config.py` (4 tests: directory scoping, root under a skipped-name ancestor, example
config validity/sanitisation, `HELPME.md` pointer).

### 7.15 P3 — Hygiene (fixed 2026-12-08)

- Duplicate import of `server_log_collector` at `maintenance_workflow.py:1` and `:22`. **Fixed** (one import).
- Unused `LocalProjectAccess`/`RemoteProjectAccess` imports at `codebase_intelligence_agent.py:9-12`. **Fixed** (only
  `ProjectAccessError` remains). The unused `project_access` local in `maintenance_workflow.py` is a deliberate
  placeholder for the project-access object and still present.
- `log_health_reporter.py` no longer imports `smtplib` or `email.mime.*`; `email_sender.py` imports only `Path` and
  `Iterable`. **Already clean.**
- `repo_map.py` skip rule `any(part in SKIP_DIRS for part in path.parts)` skipped the entire tree if any **ancestor**
  directory was named `build`, `dist`, `venv`, etc. — so running it from a checkout under `…/build/…` produced an
  empty map. **Fixed**: the check now uses the path relative to the scanned root
  (`path.relative_to(root_path).parts`), covered by `test_repo_map_and_config.py`.
- `requirements.txt` was a 172-line `pip freeze` carrying `torch`, `transformers`, `accelerate`, `peft`, the OCR
  stack (`surya-ocr`, `marker-pdf`, `pdftext`, `opencv-python-headless`), `weasyprint`, `python-pptx`, `openpyxl`,
  `pandas` and more — none of it imported by the platform. **Fixed**:

  | File | Contents |
  |---|---|
  | `requirements.txt` | 9 direct runtime deps, bounded to the next major (`openai`, `google-genai`, `python-dotenv`, `chromadb`, `requests`, `reportlab`, `O365`, `PySide6`, `scikit-learn`). |
  | `requirements-dev.txt` | `-r requirements.txt` plus `pytest`. |
  | `requirements.lock.txt` | Exact pins for the 115-package runtime+test closure (includes chromadb's `kubernetes`/`uvicorn[standard]` deps, excludes torch/OCR). |

  Verified with `pip install --dry-run -r requirements.lock.txt` ("already satisfied" for every pin) and `pip check`
  ("No broken requirements found"). `test_requirements.py` guards the split: direct imports are covered, every pin is
  exact, and the retired heavy packages cannot reappear. `.gitignore` and the README install steps are updated.

### 7.16 Safety note on the send capability

`email_reader.send_email` / `reply_to_email` can send real mail. The GUI still only copies drafts, so email-triage
replies are never auto-sent — that posture holds. The log-health reporter, however, **does** send automatically
(by design), and it now sends to real internal and personal (Gmail bcc) addresses. If a Send button is added to the
GUI, keep it behind explicit confirmation and consider a dry-run mode (`o365_send` has none). `reply_to_email` also
reaches into the private `o365_send._get_account`, coupling the adapter to sender internals.

### 7.17 P1 — Send failures are reported as success (fixed 2026-12-07)

`o365_send.send_email` never raises: it logs and returns `False`. The thin `email_sender.send_report_email` now
checks that boolean and raises `RuntimeError`, `run_once` records `"email": "failed: ..."`, and `main --once`
returns **1** unless the cycle completed *and* the email was sent. Covered by
`test_send_report_email_raises_when_transport_fails` and the exit-code check in §6.8.

### 7.18 P2 — `email_sender` was half-dead code (fixed 2026-12-07)

The unreachable SMTP/module dispatch (`_send_via_smtp`, `_send_via_module`, `_invoke_sender`), its imports and its
`from_address`/`config` parameters were deleted. `email_sender.py` is now a 33-line O365 adapter with a single
`send_report_email(...)` that forwards to `email_reader.send_email` and raises on failure. The reporter config no
longer carries SMTP keys.

### 7.19 P3 — Artifacts in the tree (fixed 2026-12-07)

`dummy.pdf` (0 B, root) was left over from attachment testing; `log_health_reporter.log`, `log_health_reports/` and
`log_health_state.json` are runtime output. `dummy.pdf` is deleted and all of these are now ignored by `.gitignore`
(§7.4). `maintenance_workspace/` and `maintenance_workspaces/` are ignored too.

### 7.20 P2 — Endpoint scripts broke pytest collection (fixed 2026-12-07)

`test_production_api.py` and `test_production_endpoints.py` are manual explorers, not tests: both instantiated
`ProductionAPIClient()` and made live calls at **import** time. Consequences:

- `pytest test_production_endpoints.py` failed with `ValueError: PRODUCTION_API_KEY is not set`, because nothing had
  loaded `.env` yet.
- In a full run it only worked by accident of import order (an earlier module called `load_dotenv()`).
- `test_production_endpoints.py` hardcoded `project_id = "sttt_etl"`, which no longer exists (the registry exposes
  `sttt`), so the full suite died with `ProductionAPIError` whenever the module was imported after `.env` was loaded.

Fixed: both scripts now do their work inside `main()` behind `if __name__ == "__main__"`, matching the other
script-style files, so pytest collects nothing from them. The project id defaults to `sttt` and can be overridden
as `python test_production_endpoints.py <project_id>`.

### 7.21 P2 — Remote projects ignored their own `REPO_MAP.md` (fixed 2026-12-07)

`RemoteProjectAccess.read_repository_map` (`project_access.py:53`) always synthesized a map from `/summary` +
`/files`. The production API exposes the real map at `/projects/{id}/file?path=REPO_MAP.md` (paginated with
`next_start_line`), and projects such as `sttt` ship one. The agent therefore investigated from a flat two-item
file list instead of the generated "Repository Discovery Map" with its Module Directory, Symbol Index and
Logic/Call Graph sections that its system prompt tells it to navigate.

Fixed:

- `_find_repository_map` looks for a root-level `REPO_MAP.md` in the `/files` listing (exact match, then
  case-insensitive; normalises `./` and backslashes).
- When present, the map is fetched through `get_file_text(..., max_bytes=MAX_REPO_MAP_BYTES)` (2 MB), which
  already follows pagination.
- On `ProductionAPIError`/`OSError` the code logs a warning and falls back to the generated map, so a transient
  file error does not abort a maintenance run.
- The fallback is now headed `# Generated Repository Map` and states that it has no symbol index or call graph,
  so the model treats it as weaker evidence than a real map.

`codebase_intelligence_agent.read_repository_map` needed no change; `maintenance_workflow` and
`project_registry_client` both get this through `RemoteProjectAccess`. Covered by four tests in
`test_remote_investigation_flow.py` (preferred map, case-insensitive match, generated fallback, fetch failure),
and confirmed live against `sttt` (§6.11).

### 7.22 P1 — Triage crashed on every API-loaded project (fixed 2026-12-08)

`project_registry_client.load_workflow_projects` attaches `access=RemoteProjectAccess(...)` to each entry so the
codebase investigator can read remote files. `email_workflow.process_email` passed that whole entry to
`log_investigation_agent.investigate_issue`, which serialises its context with `json.dumps`:

```
TypeError: Object of type RemoteProjectAccess is not JSON serializable
when serializing dict item 'access'
```

The GUI populates its project list from the API, so **triage failed for all 14 registered projects** before the
investigation call. The unit tests missed it because they used plain dicts.

Fixed: triage builds `project_details` without `access` (matching what `maintenance_workflow` already did for its
log investigation). Covered by `test_email_workflow_contract.py` (2 tests: non-serialisable `access` is stripped and
`json.dumps` succeeds; local project fields are preserved).

### 7.23 P3 — `email_agent_action.py` is not Python (open)

The file is 124 bytes of prose ("draft a reply, is it a new item or already in task list…") saved with a `.py`
extension. Importing it raises `SyntaxError`; `repo_map.py` happens to tolerate it. It is not referenced by any
module, so runtime is unaffected, but it is a landmine for tools that import or parse every `.py` file.

Recommendation: rename to `email_agent_action.md` (or delete if it was a scratch note). Left untouched because the
text may be yours; the E2E script skips non-Python files and reports them instead of failing.

---

## 8. Recommended actions

### Now (small, high value)

1. ~~Fix the empty token default in `o365_fetch.py` and `o365_send.py`, and correct the docstrings (`o365_mail.py`, default token names).~~ ✅ Done 2026-12-07; the nonexistent-script references were removed on 2026-12-08 (finding 8).
2. ~~Map `key_signals` → issues and `recommended_action` → recommendations in `log_health_pdf.normalize_health_report`; add a regression test with a real health-agent payload.~~ ✅ Done 2026-12-07; `test_log_health_pdf.py` (5 tests) and a rendered-PDF check.
3. ~~Make send failures visible: have `email_sender.send_report_email` raise on `False` from the adapter, propagate it through `run_once`, and exit non-zero from `--once` when email did not send (finding 17).~~ ✅ Done 2026-12-07; covered by `test_email_sender.py` and the exit-code check.
4. ~~Remove or properly route the dead `email_sender` branch, and drop the now-inert SMTP keys/imports (finding 18).~~ ✅ Done 2026-12-07; `email_sender.py` is now a thin O365 adapter and the SMTP config keys are gone.
5. ~~Add `reportlab` to `requirements.txt` (finding 5).~~ ✅ Done 2026-12-07.

### Next

6. ~~Fix the two stale remote-access tests (mock `get_file_text`).~~ ✅ Done 2026-12-07; full suite is now 68 passed.
7. ~~Handle pytest exit code 5 in `automated_test_runner`.~~ ✅ Done 2026-12-07.
8. ~~Fix `rag_maintenance.py` default script paths; add a `--scripts-dir` option.~~ ✅ Done 2026-12-07.
9. ~~Add `max_bytes` to `LocalProjectAccess.read_source_file` (or remove the keyword at the call site).~~ ✅ Done 2026-12-07.
10. ~~Extend provider support to the user-visible path (triage classification, drafting, log health) and label the
    dropdown accurately.~~ ✅ Done 2026-12-08 (§7.11). Full Gemini parity for maintenance reasoning agents remains open.
11. ~~Let remote projects use their own `REPO_MAP.md` instead of a synthesized file list.~~ ✅ Done 2026-12-07 (§7.21).
12. ~~GUI: parse `email_category` / `email_responses` and reflect the workflow status in the badge.~~ ✅ Done 2026-12-08 (§7.12).
13. ~~Return `no_match` for an empty project registry instead of raising.~~ ✅ Done 2026-12-08 (§7.13).

### Later

14. ~~Add a `.gitignore` (including `log_health_reports/`, `log_health_reporter.log`, `log_health_state.json`), delete `maintenance_workspace/sttt/.env` and `dummy.pdf`.~~ ✅ Done 2026-12-07. **Rotate the exposed keys** (the only remaining P1 action).
15. Convert the remaining script-style live-API files into mocked pytest cases so the suite is CI-able. (The two endpoint explorers no longer run at import.)
16. ~~Regenerate `REPO_MAP.md` after the code settles; delete or regenerate `HELPME.md`.~~ ✅ Done 2026-12-08 (§7.14).
17. ~~Reconcile `workflow_ui_config.json` with the actual project/log mapping.~~ ✅ Done 2026-12-08 (§7.14).
18. ~~Add tests for `log_health_reporter`, `log_health_pdf`, `email_sender`, `o365_send` and `email_reader`.~~ ✅ Done 2026-12-07 (`test_log_health_pdf.py`, `test_email_sender.py`); `o365_send`/`email_reader` remain thin Graph wrappers without direct unit tests.
19. Extend Gemini support to maintenance reasoning agents (matching, investigation, planning, evaluation, reporting,
    code modification). The codebase-investigation tool loop needs a Gemini function-calling rewrite first.
20. ~~Split `requirements.txt` into direct dependencies plus a pinned lockfile; drop unused heavy packages.~~ ✅ Done 2026-12-08 (§7.15).
21. ~~Add a live end-to-end smoke test and fix what it finds.~~ ✅ Done 2026-12-08 (§6.15); it caught the triage/`access` crash (§7.22).
22. Rename `email_agent_action.py` to `.md` (or delete it) so tools that import every `.py` stop tripping (§7.23).

---

## 9. Useful commands

```powershell
# Run the collectable tests (excludes the live-API script)
.\.venv\Scripts\python.exe -m pytest -q --ignore=test_code_modification_real.py

# Mail/report adapter tests only (mocked, no network)
.\.venv\Scripts\python.exe -m pytest -q test_email_sender.py

# Script-style component checks (call live OpenAI where noted)
python -c "import test_codebase_intelligence_agent as t; t.main()"
python -c "import test_isolated_workspace_manager as t; t.main()"
python -c "import test_automated_test_runner as t; t.main()"
python -c "import test_code_modification_agent as t; t.main()"
python -c "import test_repair_orchestrator as t; t.main()"

# Live end-to-end smoke test (real API calls; sends one email unless --no-email)
.\.venv\Scripts\python.exe e2e_smoke.py
.\.venv\Scripts\python.exe e2e_smoke.py --no-email --no-maintenance

# Regenerate the repository map
python -c "from pathlib import Path; from repo_map import build_repo_map; build_repo_map(Path('.'), Path('REPO_MAP.md'))"

# Log-health reporter (one cycle; --once does not write state)
python log_health_reporter.py --config log_health_reporter_config.json --once

# Inspect the last reporter run
Get-Content log_health_reporter.log -Tail 30
Get-ChildItem log_health_reports
```

---

## 10. Review limitations

- The `.venv` tree, caches, and the binary ChromaDB contents were not audited.
- `log_health_reporter.py`'s scheduler loop was not exercised; the E2E run covered its components (health
  assessment, PDF render, Graph send) directly, and earlier maintainer runs covered the CLI (§6.15).
- PDF text was extracted from the PDF content streams directly (no `pypdf`/`pdfminer` installed); layout/visual
  fidelity was not checked.
- Email delivery was not re-tested (no messages were sent by the reviewer); the failure-handling defect was
  reproduced by monkeypatching the adapter, and the new adapter behaviour is covered by `test_email_sender.py`.
- SMTP removal was verified by compilation, the mocked tests, an exit-code check and a text search; no live SMTP
  server was involved (none was ever configured).
- The script-style tests that call live OpenAI were not executed; their correctness is unverified.
