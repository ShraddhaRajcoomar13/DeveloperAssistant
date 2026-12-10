# Repository Discovery Map

> **Agent Instructions:** Read **Section 1 (Module Directory)** first to locate the relevant file by purpose. Consult **Section 2 (Symbol Index)** to identify class/function names and line ranges before inspecting **Section 3 (Logic & Call Graph)** or opening source files.

---

## 1. Module Directory (Purpose First)

| Module | Primary Purpose | Classes | Functions | Config/Vars |
| :--- | :--- | :---: | :---: | :---: |
| `automated_test_runner.py` | Provides function(s): run_tests. | 0 | 1 | 4 |
| `code_modification_agent.py` | Provides function(s): calculate_sha256, resolve_workspace_file, read_affected_files, extract_functions. | 0 | 13 | 4 |
| `codebase_intelligence_agent.py` | Provides function(s): read_repository_map, read_source_file, investigate_codebase. | 0 | 3 | 4 |
| `data_prep/check_splits.py` | Provides function(s): load_records. | 0 | 1 | 3 |
| `data_prep/inspect_dataset.py` | Provides function(s): inspect_dataset. | 0 | 1 | 1 |
| `depreciated_fine_tuning/baseline.py` | Configuration / script module (baseline). | 0 | 0 | 2 |
| `depreciated_fine_tuning/check_access.py` | Configuration / script module (check_access). | 0 | 0 | 2 |
| `depreciated_fine_tuning/fine_tune.py` | Configuration / script module (fine_tune). | 0 | 0 | 2 |
| `depreciated_fine_tuning/upload_training_files.py` | Configuration / script module (upload_training_files). | 0 | 0 | 3 |
| `e2e_smoke.py` | Live end-to-end smoke test for the email triage / maintenance platform. | 0 | 13 | 6 |
| `email_agent_action.py` | SyntaxError on line 1: invalid syntax | 0 | 0 | 0 |
| `email_classifier_rag.py` | Provides function(s): build_prompt, validate_result, classify_with_openai, classify_with_gemini. | 0 | 5 | 4 |
| `email_reader.py` | email_reader.py - reads and sends from the agent's mailbox with its own O365 token. | 0 | 4 | 4 |
| `email_response_agent.py` | Provides function(s): build_response_prompt, draft_with_openai, draft_with_gemini, draft_email_response. | 0 | 4 | 3 |
| `email_sender.py` | Send the scheduled log-health report through the agent's Office 365 mailbox. | 0 | 1 | 0 |
| `email_workflow.py` | Provides function(s): process_email. | 0 | 1 | 0 |
| `isolated_workspace_manager.py` | Provides function(s): is_within_directory, is_sensitive_file, calculate_sha256, create_isolated_workspace. | 0 | 4 | 5 |
| `log_health_agent.py` | Provides function(s): collect_project_logs, _assess_single_project_openai, _assess_single_project_gemini, check_all_projects_health. | 0 | 5 | 4 |
| `log_health_pdf.py` | Build a structured PDF log health report, optionally polished by Gemini. | 0 | 11 | 5 |
| `log_health_reporter.py` | Run the log health check on a fixed interval and email a PDF report. | 0 | 13 | 2 |
| `log_investigation_agent.py` | Provides function(s): investigate_issue. | 0 | 1 | 2 |
| `maintenance_planning_agent.py` | Provides function(s): create_maintenance_plan. | 0 | 1 | 2 |
| `maintenance_reporting_agent.py` | Provides function(s): create_maintenance_report. | 0 | 1 | 2 |
| `maintenance_workflow.py` | Provides function(s): normalize_evaluation, normalize_maintenance_plan, request_human_approval, process_maintenance_email. | 0 | 4 | 0 |
| `not_used_local_LLM/test_torch.py` | Configuration / script module (test_torch). | 0 | 0 | 3 |
| `o365_fetch.py` | o365_fetch.py - fetch recent Office 365 emails as plain dicts (read only). | 1 | 11 | 8 |
| `o365_send.py` | o365_send.py - minimal Office 365 email sender (send only). | 0 | 4 | 2 |
| `plan_evaluation_agent.py` | Provides function(s): evaluate_maintenance_plan. | 0 | 1 | 2 |
| `production_api_client.py` | Read-only client for the Production File Access API. | 2 | 1 | 0 |
| `project_access.py` | Uniform read access to a project, local or remote. | 3 | 1 | 3 |
| `project_matching_agent.py` | Provides function(s): match_projects. | 0 | 1 | 2 |
| `project_registry_client.py` | Turn the production /projects payload into the registry shape the matching agent expects. | 0 | 1 | 0 |
| `rag_maintenance.py` | Defines RAGMaintenanceManager and 2 function(s). | 1 | 2 | 1 |
| `rag_prep/compare_providers_rag.py` | Configuration / script module (compare_providers_rag). | 0 | 0 | 5 |
| `rag_prep/evaluate_no_rag.py` | Provides function(s): load_test_data, evaluate. | 0 | 2 | 2 |
| `rag_prep/evaluate_rag.py` | Provides function(s): load_test_data, evaluate_retrieval. | 0 | 2 | 2 |
| `rag_prep/evaluate_retrieval_rag.py` | Provides function(s): load_test_data, evaluate_retrieval. | 0 | 2 | 1 |
| `rag_prep/ingest_doc_rag.py` | Provides function(s): load_training_data, ingest. | 0 | 2 | 3 |
| `repair_orchestrator.py` | Provides function(s): run_repair_cycle. | 0 | 1 | 1 |
| `repo_map.py` | Provides function(s): first_line_doc, infer_purpose_from_ast, extract_logic_summary, format_args. | 0 | 6 | 1 |
| `retrieve_context_rag.py` | Provides function(s): retrieve_similar_emails. | 0 | 1 | 2 |
| `server_log_collector.py` | Collect logs, grouped errors and dependency health for one remote project. | 0 | 3 | 0 |
| `test_adversarial_maintenance_workflow.py` | Defines class(es): AdversarialWorkflowTests. | 1 | 0 | 0 |
| `test_automated_test_runner.py` | Provides function(s): create_test_file, main, _fake_process, test_no_tests_collected_is_passing. | 0 | 5 | 0 |
| `test_code_modification_agent.py` | Provides function(s): main. | 0 | 1 | 0 |
| `test_code_modification_real.py` | Provides function(s): main. | 0 | 1 | 0 |
| `test_code_modification_security.py` | Provides function(s): test_approved_function_change_is_allowed, test_module_constant_modification_is_blocked, test_unapproved_function_change_is_blocked, test_class_attribute_change_is_blocked. | 0 | 11 | 0 |
| `test_codebase_intelligence_agent.py` | Provides function(s): create_sample_project, main. | 0 | 2 | 0 |
| `test_email_response_agent.py` | Configuration / script module (test_email_response_agent). | 0 | 0 | 3 |
| `test_email_sender.py` | Tests for the report email adapter. | 0 | 3 | 0 |
| `test_email_workflow.py` | Configuration / script module (test_email_workflow). | 0 | 0 | 5 |
| `test_email_workflow_contract.py` | Regression tests for the project metadata handed to triage agents. | 1 | 2 | 0 |
| `test_isolated_workspace_manager.py` | Provides function(s): main. | 0 | 1 | 0 |
| `test_local_project_access.py` | Tests for local project read access limits. | 0 | 4 | 0 |
| `test_log_health_pdf.py` | Tests for the log-health normaliser and PDF field mapping. | 0 | 6 | 2 |
| `test_log_investigation_agent.py` | Configuration / script module (test_log_investigation_agent). | 0 | 0 | 5 |
| `test_maintenance_planning_agent.py` | Configuration / script module (test_maintenance_planning_agent). | 0 | 0 | 6 |
| `test_maintenance_reporting_agent.py` | Configuration / script module (test_maintenance_reporting_agent). | 0 | 0 | 11 |
| `test_maintenance_workflow.py` | Manual end-to-end check of the full maintenance workflow. | 0 | 1 | 1 |
| `test_maintenance_workflow_code_defect.py` | Configuration / script module (test_maintenance_workflow_code_defect). | 0 | 0 | 12 |
| `test_plan_evaluation_agent.py` | Configuration / script module (test_plan_evaluation_agent). | 0 | 0 | 8 |
| `test_production_api.py` | Manual API smoke check. | 0 | 1 | 0 |
| `test_production_endpoints.py` | Manual endpoint explorer. | 0 | 1 | 1 |
| `test_project_matching_agent.py` | Configuration / script module (test_project_matching_agent). | 0 | 0 | 2 |
| `test_project_matching_empty.py` | Tests for the empty-project-registry case in project matching. | 0 | 2 | 1 |
| `test_provider_routing.py` | Tests for provider dispatch and provider threading through the workflows. | 0 | 6 | 0 |
| `test_rag_maintenance_paths.py` | Tests for pipeline script resolution in rag_maintenance. | 0 | 4 | 0 |
| `test_remote_investigation_flow.py` | Provides function(s): _fake_api, test_remote_read_repository_map_uses_api, test_remote_repository_map_prefers_the_project_map, test_remote_repository_map_match_is_case_insensitive. | 0 | 9 | 0 |
| `test_repair_orchestrator.py` | Provides function(s): main. | 0 | 1 | 0 |
| `test_repo_map_and_config.py` | Tests for repository-map scoping and shipped configuration files. | 0 | 5 | 1 |
| `test_requirements.py` | Tests for the split dependency files (requirements.txt / lockfile). | 0 | 7 | 3 |
| `test_workflow_result_formatting.py` | Tests for parsing triage and maintenance results into the GUI panes. | 0 | 8 | 2 |
| `workflow_studio.py` | Defines ApprovalDialog, EmailFetchWorker, LogHealthWorker and 5 function(s). | 7 | 5 | 4 |

---

## 2. Symbol Index (Names, Signatures & Locations)

### `automated_test_runner.py`
*Provides function(s): run_tests.*

- **VAR** `MAX_REPAIR_ATTEMPTS` (L8): `3`
- **VAR** `DEFAULT_TIMEOUT` (L9): `300`
- **VAR** `PASSING_RETURN_CODES` (L13): `{0, 5}`
- **VAR** `NO_TESTS_RETURN_CODE` (L14): `5`
- **FUNC** `run_tests(workspace_path, attempt, timeout_seconds)` (L17-L112) — No description provided.

### `code_modification_agent.py`
*Provides function(s): calculate_sha256, resolve_workspace_file, read_affected_files, extract_functions.*

- **VAR** `OPENAI_MODEL` (L16): `os.getenv('OPENAI_MODEL', 'gpt-4.1-mini-2025-04-14`
- **VAR** `MAX_SOURCE_CHARS` (L21): `20000`
- **VAR** `MAX_OUTPUT_CHARS` (L22): `40000`
- **VAR** `SYSTEM_INSTRUCTIONS` (L25): `'\nYou are a Software Code Modification Agent.\n\n`
- **FUNC** `calculate_sha256(content)` (L57-L62) — No description provided.
- **FUNC** `resolve_workspace_file(workspace, relative_path)` (L65-L109) — No description provided.
- **FUNC** `read_affected_files(workspace, affected_files)` (L116-L151) — No description provided.
- **FUNC** `extract_functions(source)` (L158-L205) — Extract module-level functions and class methods.
- **FUNC** `resolve_approved_functions(original_content, approved_functions, relative_path)` (L208-L269) — Resolve approved names to exact qualified function names.
- **FUNC** `structural_fingerprint(source, approved_functions)` (L276-L333) — Create an AST representation of the complete source file.
- **FUNC** `validate_function_changes(original_content, updated_content, approved_functions, relative_path)` (L336-L413) — Verify that changes are restricted to approved function bodies.
- **FUNC** `extract_imports(source)` (L420-L428) — No description provided.
- **FUNC** `validate_import_changes(original_content, updated_content, relative_path)` (L431-L460) — No description provided.
- **FUNC** `validate_python_syntax(source, relative_path)` (L463-L472) — No description provided.
- **FUNC** `stage_file(target, content)` (L479-L514) — No description provided.
- **FUNC** `atomic_restore(target, original_content)` (L517-L533) — No description provided.
- **FUNC** `modify_project_code(workspace_path, maintenance_plan, evaluation)` (L540-L966) — No description provided.

### `codebase_intelligence_agent.py`
*Provides function(s): read_repository_map, read_source_file, investigate_codebase.*

- **VAR** `OPENAI_MODEL` (L13): `os.getenv('OPENAI_MODEL', 'gpt-4.1-mini-2025-04-14`
- **VAR** `MAX_DISCOVERY_STEPS` (L18): `8`
- **VAR** `MAX_SOURCE_CHARS` (L19): `12000`
- **VAR** `SYSTEM_INSTRUCTIONS` (L22): `'\nYou are a Codebase Intelligence Agent.\n\nYour `
- **FUNC** `read_repository_map(project_path)` (L62-L82) — Read the existing REPO_MAP.md.
- **FUNC** `read_source_file(project_path, relative_path)` (L88-L127) — Read an individual source file discovered through the map.
- **FUNC** `investigate_codebase(email, category, project, logs, max_steps)` (L131-L296) — Investigate an issue using recursive repository discovery.

### `data_prep/check_splits.py`
*Provides function(s): load_records.*

- **VAR** `FILES` (L6): `{'train': 'train.jsonl', 'validation': 'validation`
- **VAR** `datasets` (L22): `{name: load_records(filename) for name, filename i`
- **VAR** `all_emails` (L27): `{}`
- **FUNC** `load_records(filename)` (L12-L20) — No description provided.

### `data_prep/inspect_dataset.py`
*Provides function(s): inspect_dataset.*

- **VAR** `INPUT_FILE` (L7): `Path('test.jsonl')`
- **FUNC** `inspect_dataset(path)` (L9-L94) — No description provided.

### `depreciated_fine_tuning/baseline.py`
*Configuration / script module (baseline).*

- **VAR** `client` (L7): `OpenAI()`
- **VAR** `response` (L9): `client.responses.create(model='gpt-4.1-mini-2025-0`

### `depreciated_fine_tuning/check_access.py`
*Configuration / script module (check_access).*

- **VAR** `api_key` (L8): `os.getenv('OPENAI_API_KEY')`
- **VAR** `response` (L13): `requests.get('https://api.openai.com/v1/fine_tunin`

### `depreciated_fine_tuning/fine_tune.py`
*Configuration / script module (fine_tune).*

- **VAR** `client` (L6): `OpenAI()`
- **VAR** `job` (L8): `client.fine_tuning.jobs.create(training_file='file`

### `depreciated_fine_tuning/upload_training_files.py`
*Configuration / script module (upload_training_files).*

- **VAR** `client` (L7): `OpenAI()`
- **VAR** `FILES` (L9): `{'training': Path('train.jsonl'), 'validation': Pa`
- **VAR** `uploaded` (L14): `{}`

### `e2e_smoke.py`
*Live end-to-end smoke test for the email triage / maintenance platform.*

- **VAR** `BASE_DIR` (L35): `Path(__file__).resolve().parent`
- **VAR** `LOG_PATH` (L36): `BASE_DIR / 'e2e_smoke.log'`
- **VAR** `TRIAGE_EMAIL` (L38): `'Subject: STTT import failed overnight\n\nGood mor`
- **VAR** `MAINTENANCE_EMAIL` (L49): `"Subject: STTT import fails when the database conn`
- **VAR** `REQUIRED_ENV` (L61): `('OPENAI_API_KEY', 'GEMINI_API_KEY', 'PRODUCTION_A`
- **VAR** `STAGES` (L355): `[('environment', stage_environment), ('imports', s`
- **FUNC** `_capture(label, func)` (L72-L77) — Run func, sending its chatter to e2e_smoke.log instead of the console.
- **FUNC** `_brief(text, limit)` (L80-L82) — No description provided.
- **FUNC** `stage_environment(ctx)` (L85-L108) — No description provided.
- **FUNC** `stage_imports(ctx)` (L111-L138) — No description provided.
- **FUNC** `stage_api_data(ctx)` (L141-L165) — No description provided.
- **FUNC** `stage_rag(ctx)` (L168-L175) — No description provided.
- **FUNC** `stage_mail_read(ctx)` (L178-L187) — No description provided.
- **FUNC** `stage_triage(ctx)` (L190-L219) — No description provided.
- **FUNC** `stage_maintenance(ctx)` (L222-L254) — No description provided.
- **FUNC** `stage_log_health(ctx)` (L257-L289) — No description provided.
- **FUNC** `stage_email(ctx)` (L292-L309) — No description provided.
- **FUNC** `stage_gui(ctx)` (L312-L352) — No description provided.
- **FUNC** `main(argv)` (L369-L428) — No description provided.

### `email_classifier_rag.py`
*Provides function(s): build_prompt, validate_result, classify_with_openai, classify_with_gemini.*

- **VAR** `OPENAI_MODEL` (L18): `os.getenv('OPENAI_MODEL', 'gpt-4.1-mini-2025-04-14`
- **VAR** `GEMINI_MODEL` (L23): `os.getenv('GEMINI_MODEL', 'gemini-3.8-flash')`
- **VAR** `CATEGORIES` (L28): `['General_Tech_Support', 'ETL_Job_Failure', 'ETL_F`
- **VAR** `SYSTEM_INSTRUCTIONS` (L45): `'\nYou are an email intent classification system.\`
- **FUNC** `build_prompt(email, examples)` (L67-L98) — No description provided.
- **FUNC** `validate_result(response_text)` (L105-L116) — No description provided.
- **FUNC** `classify_with_openai(email, examples, use_rag)` (L123-L170) — No description provided.
- **FUNC** `classify_with_gemini(email, examples, use_rag)` (L177-L226) — No description provided.
- **FUNC** `classify_email(email, examples, use_rag, provider)` (L233-L247) — Classify with the requested provider (`openai` or `gemini`).

### `email_reader.py`
*email_reader.py - reads and sends from the agent's mailbox with its own O365 token.*

- **VAR** `__all__` (L28): `['fetch_recent_emails', 'format_email_for_editor',`
- **VAR** `log` (L30): `logging.getLogger(__name__)`
- **VAR** `TOKEN_FILE` (L33): `os.getenv('EMAIL_TOKEN_FILE', 'token.json')`
- **VAR** `_lock` (L36): `threading.Lock()`
- **FUNC** `fetch_recent_emails(days, max_items)` (L39-L45) — Emails from the last `days`, newest first.
- **FUNC** `format_email_for_editor(msg)` (L48-L56) — No description provided.
- **FUNC** `send_email(to, subject, body, cc, bcc, attachments, html)` (L59-L68) — Send a new email from this mailbox. Returns True on success, False on failure (logged).
- **FUNC** `reply_to_email(msg, body, *, reply_all, html)` (L71-L99) — Reply to an email from fetch_recent_emails. Returns True on success, False on failure (logged).

### `email_response_agent.py`
*Provides function(s): build_response_prompt, draft_with_openai, draft_with_gemini, draft_email_response.*

- **VAR** `OPENAI_MODEL` (L17): `os.getenv('OPENAI_MODEL', 'gpt-4.1-mini-2025-04-14`
- **VAR** `GEMINI_MODEL` (L22): `os.getenv('GEMINI_MODEL', 'gemini-3.8-flash')`
- **VAR** `SYSTEM_INSTRUCTIONS` (L32): `"\nYou are a professional business email response `
- **FUNC** `build_response_prompt(email, category, investigation, fix_status)` (L55-L80) — No description provided.
- **FUNC** `draft_with_openai(prompt)` (L87-L121) — No description provided.
- **FUNC** `draft_with_gemini(prompt)` (L128-L158) — No description provided.
- **FUNC** `draft_email_response(email, category, investigation, fix_status, provider)` (L165-L198) — No description provided.

### `email_sender.py`
*Send the scheduled log-health report through the agent's Office 365 mailbox.*

- **FUNC** `send_report_email(*, to, cc, bcc, subject, body_text, pdf_path)` (L14-L40) — Send `body_text` with `pdf_path` attached.

### `email_workflow.py`
*Provides function(s): process_email.*

- **FUNC** `process_email(email, projects, logs_by_project, provider)` (L9-L113) — Coordinates the email classification,

### `isolated_workspace_manager.py`
*Provides function(s): is_within_directory, is_sensitive_file, calculate_sha256, create_isolated_workspace.*

- **VAR** `EXCLUDED_DIRECTORIES` (L11): `{'.git', '.venv', 'venv', 'env', '__pycache__', 'n`
- **VAR** `EXCLUDED_FILES` (L30): `{'.env', 'id_rsa', 'id_ed25519', 'id_ecdsa', 'id_d`
- **VAR** `EXCLUDED_EXTENSIONS` (L41): `{'.pem', '.key', '.p12', '.pfx', '.crt', '.cer', '`
- **VAR** `EXCLUDED_NAME_PARTS` (L53): `{'private_key', 'private-key', 'secret', 'credenti`
- **VAR** `MANIFEST_NAME` (L64): `'MAINTENANCE_WORKSPACE_MANIFEST.json'`
- **FUNC** `is_within_directory(path, directory)` (L67-L74) — Return True if path is inside directory or equals it.
- **FUNC** `is_sensitive_file(filename)` (L77-L95) — Identify files that should never enter an isolated workspace.
- **FUNC** `calculate_sha256(file_path)` (L98-L107) — Calculate a SHA-256 hash for audit purposes.
- **FUNC** `create_isolated_workspace(project_path, workspace_root, maintenance_plan, evaluation)` (L110-L412) — Create a secure, isolated copy of a project.

### `log_health_agent.py`
*Provides function(s): collect_project_logs, _assess_single_project_openai, _assess_single_project_gemini, check_all_projects_health.*

- **VAR** `OPENAI_MODEL` (L10): `os.getenv('OPENAI_MODEL', 'gpt-4.1-mini-2025-04-14`
- **VAR** `GEMINI_MODEL` (L11): `os.getenv('GEMINI_MODEL', 'gemini-3.8-flash')`
- **VAR** `MAX_LOG_CHARS` (L12): `12000`
- **VAR** `SYSTEM_INSTRUCTIONS` (L14): `'\nYou are a Log Health Monitoring Agent.\nGiven a`
- **FUNC** `collect_project_logs(projects, logs_by_project, max_chars_per_project)` (L27-L80) — Gather logs per project from explicit logs_by_project and/or project log files on disk.
- **FUNC** `_assess_single_project_openai(project_name, project_meta, log_text)` (L83-L100) — No description provided.
- **FUNC** `_assess_single_project_gemini(project_name, project_meta, log_text)` (L103-L123) — No description provided.
- **FUNC** `check_all_projects_health(projects, logs_by_project, provider)` (L126-L169) — Collect logs per project and return a health report for every project.
- **FUNC** `format_health_report_text(report)` (L172-L191) — Render a concise, readable status summary across all checked projects.

### `log_health_pdf.py`
*Build a structured PDF log health report, optionally polished by Gemini.*

- **VAR** `logger` (L13): `logging.getLogger(__name__)`
- **VAR** `STATUS_COLORS` (L16): `{'HEALTHY': '#14532d', 'WARNING': '#a16207', 'CRIT`
- **VAR** `STATUS_BG` (L23): `{'HEALTHY': '#dcfce7', 'WARNING': '#fef3c7', 'CRIT`
- **VAR** `_ALIASES` (L30): `{'HEALTHY': {'HEALTHY', 'OK', 'GOOD', 'PASS', 'PAS`
- **VAR** `_NO_ACTION_VALUES` (L37): `{'none', 'none required', 'no action required', 'n`
- **FUNC** `_esc(text)` (L44-L45) — No description provided.
- **FUNC** `_normalise_status(value)` (L48-L55) — No description provided.
- **FUNC** `_pick(d, *keys, default)` (L58-L62) — No description provided.
- **FUNC** `_as_list(value)` (L65-L88) — No description provided.
- **FUNC** `_drop_no_action(items)` (L91-L98) — Remove 'None required' / 'N/A' style placeholders from recommendations.
- **FUNC** `normalize_health_report(raw_report, projects_meta, scan_status)` (L102-L164) — Collapse any reasonable LLM return shape into:
- **FUNC** `overall_status(normalised)` (L167-L175) — No description provided.
- **FUNC** `status_count(normalised, target)` (L178-L179) — No description provided.
- **FUNC** `build_deterministic_summary(normalised, period_hours)` (L183-L229) — No description provided.
- **FUNC** `gemini_polish_summary(normalised, period_hours, *, model)` (L233-L279) — Ask Gemini to rephrase the deterministic data as a short exec summary.
- **FUNC** `build_pdf_report(normalised, output_path, *, title, period_hours, interval_hours, executive_summary, generated_at, agent_identity)` (L283-L515) — Render the normalised report to a PDF. Returns the written path.

### `log_health_reporter.py`
*Run the log health check on a fixed interval and email a PDF report.*

- **VAR** `logger` (L39): `logging.getLogger('log_health_reporter')`
- **VAR** `_STOP` (L41): `False`
- **FUNC** `_resolve_env(value)` (L45-L54) — No description provided.
- **FUNC** `load_config(path)` (L57-L64) — No description provided.
- **FUNC** `_defaults(cfg)` (L67-L93) — No description provided.
- **FUNC** `_load_state(path)` (L97-L103) — No description provided.
- **FUNC** `_save_state(path, state)` (L106-L108) — No description provided.
- **FUNC** `_build_project_registry(cfg)` (L112-L142) — No description provided.
- **FUNC** `_collect_logs(cfg, projects)` (L145-L195) — No description provided.
- **FUNC** `_send_email(cfg, *, subject, body_text, pdf_path)` (L199-L210) — Hand the message to the report sender, which raises if delivery fails.
- **FUNC** `run_once(cfg, interval_hours)` (L214-L334) — No description provided.
- **FUNC** `_stop_handler(signum, frame)` (L338-L341) — No description provided.
- **FUNC** `run_forever(cfg)` (L344-L392) — No description provided.
- **FUNC** `_build_arg_parser()` (L396-L404) — No description provided.
- **FUNC** `main(argv)` (L407-L443) — No description provided.

### `log_investigation_agent.py`
*Provides function(s): investigate_issue.*

- **VAR** `OPENAI_MODEL` (L10): `os.getenv('OPENAI_MODEL', 'gpt-4.1-mini-2025-04-14`
- **VAR** `SYSTEM_INSTRUCTIONS` (L20): `'\nYou are a technical log investigation agent.\n\`
- **FUNC** `investigate_issue(email, category, project, logs)` (L44-L132) — No description provided.

### `maintenance_planning_agent.py`
*Provides function(s): create_maintenance_plan.*

- **VAR** `OPENAI_MODEL` (L10): `os.getenv('OPENAI_MODEL', 'gpt-4.1-mini-2025-04-14`
- **VAR** `SYSTEM_INSTRUCTIONS` (L15): `'\nYou are a Software Maintenance Planning Agent.\`
- **FUNC** `create_maintenance_plan(email, category, project, investigation)` (L39-L189) — No description provided.

### `maintenance_reporting_agent.py`
*Provides function(s): create_maintenance_report.*

- **VAR** `OPENAI_MODEL` (L10): `os.getenv('OPENAI_MODEL', 'gpt-4.1-mini-2025-04-14`
- **VAR** `SYSTEM_INSTRUCTIONS` (L15): `'\nYou are a Software Maintenance Reporting Agent.`
- **FUNC** `create_maintenance_report(email, category, project, codebase_investigation, maintenance_plan, plan_evaluation, workspace_result, modification_result, repair_result)` (L47-L218) — No description provided.

### `maintenance_workflow.py`
*Provides function(s): normalize_evaluation, normalize_maintenance_plan, request_human_approval, process_maintenance_email.*

- **FUNC** `normalize_evaluation(evaluation)` (L23-L65) — Standardise the independent plan evaluation.
- **FUNC** `normalize_maintenance_plan(plan_response)` (L68-L93) — Extract and validate the actual maintenance plan.
- **FUNC** `request_human_approval(project_name, maintenance_plan, plan_evaluation, approval_callback)` (L96-L189) — Request explicit human approval before implementation.
- **FUNC** `process_maintenance_email(email, projects, logs_by_project, workspace_root, provider, approval_callback, api_client)` (L192-L755) — Complete maintenance workflow.

### `not_used_local_LLM/test_torch.py`
*Configuration / script module (test_torch).*

- **VAR** `a` (L5): `torch.tensor([[1.0, 2.0], [3.0, 4.0]])`
- **VAR** `b` (L6): `torch.tensor([[5.0, 6.0], [7.0, 8.0]])`
- **VAR** `result` (L9): `torch.matmul(a, b)`

### `o365_fetch.py`
*o365_fetch.py - fetch recent Office 365 emails as plain dicts (read only).*

- **VAR** `log` (L45): `logging.getLogger(__name__)`
- **VAR** `GRAPH` (L47): `'https://graph.microsoft.com/v1.0'`
- **VAR** `WELL_KNOWN_FOLDERS` (L48): `{'inbox', 'drafts', 'sentitems', 'deleteditems', '`
- **VAR** `_FIELDS` (L49): `'id,subject,from,toRecipients,ccRecipients,receive`
- **VAR** `_PREFER_TEXT` (L50): `'outlook.body-content-type="text"'`
- **VAR** `_PAGE_SIZE` (L51): `50`
- **VAR** `_lock` (L53): `threading.Lock()`
- **VAR** `_accounts` (L54): `{}`
- **CLASS** `EmailFetchError(Exception)` (L57-L58) — Configuration, authentication or Graph API failure.
- **FUNC** `fetch_recent_emails(days, max_items, *, folder, unread_only, sender, new_content_only, max_body_chars, mailbox, token_file)` (L63-L109) — Emails received in the last `days`, newest first, at most `max_items`. Raises EmailFetchError.
- **FUNC** `format_email_for_editor(msg)` (L112-L120) — No description provided.
- **FUNC** `_token_name(token_file)` (L125-L133) — Explicit argument, else O365_TOKEN_FILE, else EMAIL_TOKEN_FILE. Never an empty name.
- **FUNC** `_token_location(token_file)` (L136-L148) — No description provided.
- **FUNC** `_get_account(token_file)` (L151-L162) — No description provided.
- **FUNC** `_quote(value)` (L165-L166) — No description provided.
- **FUNC** `_folder_id(con, base, folder)` (L169-L184) — 'inbox', 'Sent Items' or 'Inbox/Processed' -> a folder id Graph accepts.
- **FUNC** `_person(recipient)` (L187-L189) — No description provided.
- **FUNC** `_display(name, address)` (L192-L195) — No description provided.
- **FUNC** `_clean(text)` (L198-L201) — No description provided.
- **FUNC** `_to_dict(m, body_field, max_body_chars)` (L204-L226) — No description provided.

### `o365_send.py`
*o365_send.py - minimal Office 365 email sender (send only).*

- **VAR** `log` (L28): `logging.getLogger(__name__)`
- **VAR** `_accounts` (L29): `{}`
- **FUNC** `_token_name(token_file)` (L32-L40) — Explicit argument, else O365_TOKEN_FILE, else EMAIL_TOKEN_FILE. Never an empty name.
- **FUNC** `_get_account(token_file)` (L43-L62) — No description provided.
- **FUNC** `_split(addresses)` (L65-L69) — 'a@x.com; b@x.com' or a list -> list of addresses.
- **FUNC** `send_email(to, subject, body, cc, bcc, attachments, html, token_file)` (L72-L98) — Send an email. Returns True on success, False on failure (logged).

### `plan_evaluation_agent.py`
*Provides function(s): evaluate_maintenance_plan.*

- **VAR** `OPENAI_MODEL` (L10): `os.getenv('OPENAI_MODEL', 'gpt-4.1-mini-2025-04-14`
- **VAR** `SYSTEM_INSTRUCTIONS` (L15): `'\nYou are an independent Software Maintenance Pla`
- **FUNC** `evaluate_maintenance_plan(email, category, project, investigation, maintenance_plan)` (L55-L161) — No description provided.

### `production_api_client.py`
*Read-only client for the Production File Access API.*

- **CLASS** `ProductionAPIError(RuntimeError)` (L6-L7) — Raised when the production API is unreachable or returns an error.
- **CLASS** `ProductionAPIClient` (L49-L151) — No description provided.
  - Method `__init__(self, base_url, api_key, timeout, session)` (L50-L60) — No description provided.
  - Method `_get(self, path, params)` (L63-L74) — No description provided.
  - Method `health(self)` (L77-L78) — No description provided.
  - Method `whoami(self)` (L80-L81) — No description provided.
  - Method `get_projects_raw(self)` (L83-L85) — Return the raw /projects payload (dict or list — shape varies by server).
  - Method `get_projects(self)` (L87-L89) — Return the /projects payload normalized to a list of project dicts.
  - Method `get_summary(self, project_id)` (L91-L92) — No description provided.
  - Method `get_files(self, project_id, **params)` (L94-L95) — No description provided.
  - Method `get_file(self, project_id, path, start_line, end_line)` (L98-L104) — No description provided.
  - Method `get_file_text(self, project_id, path, max_bytes)` (L106-L124) — Follow `next_start_line` until the file is fully retrieved.
  - Method `get_logs(self, project_id, source, limit, since_minutes, min_level)` (L127-L133) — No description provided.
  - Method `get_errors(self, project_id, source, since_hours, limit)` (L135-L139) — No description provided.
  - Method `get_dependencies(self, project_id)` (L141-L142) — No description provided.
  - Method `close(self)` (L144-L145) — No description provided.
  - Method `__enter__(self)` (L147-L148) — No description provided.
  - Method `__exit__(self, *exc)` (L150-L151) — No description provided.
- **FUNC** `_normalize_project_list(payload)` (L9-L46) — Normalize any reasonable /projects shape into a list of dicts.

### `project_access.py`
*Uniform read access to a project, local or remote.*

- **VAR** `logger` (L7): `logging.getLogger(__name__)`
- **VAR** `REPO_MAP_FILENAME` (L9): `'REPO_MAP.md'`
- **VAR** `MAX_REPO_MAP_BYTES` (L10): `2000000`
- **CLASS** `ProjectAccessError(RuntimeError)` (L32-L33) — No description provided.
- **CLASS** `LocalProjectAccess` (L36-L60) — No description provided.
  - Attributes: `kind`
  - Method `__init__(self, location)` (L39-L40) — No description provided.
  - Method `read_repository_map(self)` (L42-L46) — No description provided.
  - Method `read_source_file(self, relative_path, max_bytes)` (L48-L60) — No description provided.
- **CLASS** `RemoteProjectAccess` (L63-L133) — No description provided.
  - Attributes: `kind`
  - Method `__init__(self, api, project_id, summary)` (L66-L69) — No description provided.
  - Method `summary(self)` (L71-L74) — No description provided.
  - Method `list_source_files(self)` (L76-L78) — Returns the raw /files payload so callers can honour truncation flags.
  - Method `read_repository_map(self)` (L80-L106) — Prefer the project's own REPO_MAP.md; synthesise one if it is absent.
  - Method `_synthesize_repository_map(self, files)` (L108-L130) — Build a best-effort map from /summary + /files.
  - Method `read_source_file(self, relative_path, max_bytes)` (L132-L133) — No description provided.
- **FUNC** `_find_repository_map(files)` (L13-L29) — Return the listed path of the root REPO_MAP.md, if the project has one.

### `project_matching_agent.py`
*Provides function(s): match_projects.*

- **VAR** `OPENAI_MODEL` (L10): `os.getenv('OPENAI_MODEL', 'gpt-4.1-mini-2025-04-14`
- **VAR** `SYSTEM_INSTRUCTIONS` (L16): `'\nYou are a project matching agent.\n\nYour task `
- **FUNC** `match_projects(email, projects)` (L33-L117) — No description provided.

### `project_registry_client.py`
*Turn the production /projects payload into the registry shape the matching agent expects.*

- **FUNC** `load_workflow_projects(api)` (L5-L17) — No description provided.

### `rag_maintenance.py`
*Defines RAGMaintenanceManager and 2 function(s).*

- **VAR** `logger` (L19): `logging.getLogger(__name__)`
- **CLASS** `RAGMaintenanceManager` (L22-L233) — No description provided.
  - Method `__init__(self, base_dir, chroma_dir, backup_root, state_file, scripts_dir)` (L23-L39) — No description provided.
  - Method `_load_state(self)` (L41-L48) — No description provided.
  - Method `_save_state(self)` (L50-L54) — No description provided.
  - Method `_record_hash(record)` (L57-L59) — No description provided.
  - Method `ingest_and_deduplicate(self, new_records_path, target_jsonl_path)` (L61-L117) — Deduplicate approved records by content hash and append to target JSONL.
  - Method `backup_index(self)` (L119-L131) — Create a timestamped snapshot of the current ChromaDB directory.
  - Method `_resolve_script(self, script_name)` (L133-L151) — Find a pipeline script in `base_dir`, then in `scripts_dir`.
  - Method `_run_script(self, script_name, extra_args)` (L153-L169) — No description provided.
  - Method `rebuild_index(self, ingest_script, collection)` (L171-L179) — Run the ingestion script to rebuild or update the vector index.
  - Method `evaluate(self, retrieval_script, rag_eval_script, baseline_script)` (L181-L193) — Run retrieval, RAG classification, and baseline evaluation scripts.
  - Method `promote_or_rollback(self, promote, eval_outputs, notes)` (L195-L233) — Promote the updated index or roll back to the latest backup.
- **FUNC** `parse_args()` (L236-L288) — No description provided.
- **FUNC** `main()` (L291-L314) — No description provided.

### `rag_prep/compare_providers_rag.py`
*Configuration / script module (compare_providers_rag).*

- **VAR** `email` (L14): `"\nSubject: ETL process failed overnight\n\nThe cu`
- **VAR** `examples` (L30): `retrieve_similar_emails(email, top_k=3)`
- **VAR** `openai_result` (L57): `classify_with_openai(email, examples)`
- **VAR** `gemini_result` (L69): `classify_with_gemini(email, examples)`
- **VAR** `results` (L79): `[openai_result, gemini_result]`

### `rag_prep/evaluate_no_rag.py`
*Provides function(s): load_test_data, evaluate.*

- **VAR** `TEST_FILE` (L15): `Path('test.jsonl')`
- **VAR** `OUTPUT_FILE` (L16): `Path('no_rag_evaluation_results.csv')`
- **FUNC** `load_test_data()` (L19-L51) — No description provided.
- **FUNC** `evaluate()` (L54-L154) — No description provided.

### `rag_prep/evaluate_rag.py`
*Provides function(s): load_test_data, evaluate_retrieval.*

- **VAR** `TEST_FILE` (L8): `Path('test.jsonl')`
- **VAR** `TOP_K` (L9): `5`
- **FUNC** `load_test_data()` (L12-L44) — No description provided.
- **FUNC** `evaluate_retrieval()` (L47-L92) — No description provided.

### `rag_prep/evaluate_retrieval_rag.py`
*Provides function(s): load_test_data, evaluate_retrieval.*

- **VAR** `TEST_FILE` (L8): `Path('test.jsonl')`
- **FUNC** `load_test_data()` (L11-L41) — No description provided.
- **FUNC** `evaluate_retrieval()` (L44-L80) — No description provided.

### `rag_prep/ingest_doc_rag.py`
*Provides function(s): load_training_data, ingest.*

- **VAR** `DATA_FILE` (L12): `Path('train.jsonl')`
- **VAR** `DB_DIRECTORY` (L13): `Path('embeddings/chroma_db')`
- **VAR** `COLLECTION_NAME` (L14): `'email_classification'`
- **FUNC** `load_training_data(file_path)` (L21-L56) — No description provided.
- **FUNC** `ingest()` (L63-L100) — No description provided.

### `repair_orchestrator.py`
*Provides function(s): run_repair_cycle.*

- **VAR** `MAX_REPAIR_ATTEMPTS` (L8): `3`
- **FUNC** `run_repair_cycle(workspace_path, maintenance_plan, evaluation)` (L11-L171) — No description provided.

### `repo_map.py`
*Provides function(s): first_line_doc, infer_purpose_from_ast, extract_logic_summary, format_args.*

- **VAR** `SKIP_DIRS` (L4): `{'.git', '.venv', 'venv', '__pycache__', 'node_mod`
- **FUNC** `first_line_doc(node)` (L7-L11) — No description provided.
- **FUNC** `infer_purpose_from_ast(tree, path)` (L14-L28) — Fallback purpose inference if a module lacks a top-level docstring.
- **FUNC** `extract_logic_summary(stmts)` (L31-L76) — Extract structured logic signals and calls for Level 3 inspection.
- **FUNC** `format_args(args)` (L79-L91) — No description provided.
- **FUNC** `extract_var_names(targets)` (L94-L101) — No description provided.
- **FUNC** `build_repo_map(root, output_file)` (L104-L275) — No description provided.

### `retrieve_context_rag.py`
*Provides function(s): retrieve_similar_emails.*

- **VAR** `DB_DIRECTORY` (L4): `'embeddings/chroma_db'`
- **VAR** `COLLECTION_NAME` (L5): `'email_classification'`
- **FUNC** `retrieve_similar_emails(email, top_k)` (L8-L33) — No description provided.

### `server_log_collector.py`
*Collect logs, grouped errors and dependency health for one remote project.*

- **FUNC** `collect_project_logs_via_api(api, project_id, sources, since_minutes, since_hours)` (L4-L17) — No description provided.
- **FUNC** `_is_complete(logs_by_source, errors_by_source, deps)` (L20-L26) — No description provided.
- **FUNC** `format_for_agent(payload)` (L29-L47) — Flatten a health payload into the plain-text log block the LLM agents consume.

### `test_adversarial_maintenance_workflow.py`
*Defines class(es): AdversarialWorkflowTests.*

- **CLASS** `AdversarialWorkflowTests(unittest.TestCase)` (L11-L275) — No description provided.
  - Method `setUp(self)` (L13-L55) — No description provided.
  - Method `tearDown(self)` (L57-L58) — No description provided.
  - Method `run_workflow_with_mocks(self, evaluation, approval_callback)` (L60-L130) — No description provided.
  - Method `test_01_rejected_plan_blocks_workspace(self)` (L132-L157) — No description provided.
  - Method `test_02_denied_human_approval_blocks_workspace(self)` (L159-L185) — No description provided.
  - Method `test_03_repair_limit_is_enforced(self)` (L187-L242) — No description provided.
  - Method `test_04_repair_cycle_rejects_unapproved_plan(self)` (L244-L256) — No description provided.
  - Method `test_05_repair_cycle_rejects_missing_implementation_permission(self)` (L258-L275) — No description provided.

### `test_automated_test_runner.py`
*Provides function(s): create_test_file, main, _fake_process, test_no_tests_collected_is_passing.*

- **FUNC** `create_test_file(workspace, content)` (L9-L16) — No description provided.
- **FUNC** `main()` (L19-L111) — No description provided.
- **FUNC** `_fake_process(returncode, stdout, stderr)` (L114-L119) — No description provided.
- **FUNC** `test_no_tests_collected_is_passing(tmp_path)` (L122-L131) — No description provided.
- **FUNC** `test_real_failure_still_fails(tmp_path)` (L134-L143) — No description provided.

### `test_code_modification_agent.py`
*Provides function(s): main.*

- **FUNC** `main()` (L8-L114) — No description provided.

### `test_code_modification_real.py`
*Provides function(s): main.*

- **FUNC** `main()` (L11-L132) — No description provided.

### `test_code_modification_security.py`
*Provides function(s): test_approved_function_change_is_allowed, test_module_constant_modification_is_blocked, test_unapproved_function_change_is_blocked, test_class_attribute_change_is_blocked.*

- **FUNC** `test_approved_function_change_is_allowed()` (L14-L33) — No description provided.
- **FUNC** `test_module_constant_modification_is_blocked()` (L40-L62) — No description provided.
- **FUNC** `test_unapproved_function_change_is_blocked()` (L69-L93) — No description provided.
- **FUNC** `test_class_attribute_change_is_blocked()` (L100-L124) — No description provided.
- **FUNC** `test_unapproved_class_method_change_is_blocked()` (L131-L157) — No description provided.
- **FUNC** `test_function_signature_change_is_blocked()` (L164-L182) — No description provided.
- **FUNC** `test_new_function_addition_is_blocked()` (L189-L210) — No description provided.
- **FUNC** `test_ambiguous_function_name_is_blocked()` (L217-L243) — No description provided.
- **FUNC** `test_qualified_function_name_is_allowed()` (L250-L277) — No description provided.
- **FUNC** `test_new_import_is_blocked()` (L284-L303) — No description provided.
- **FUNC** `test_removing_existing_import_is_allowed()` (L310-L328) — No description provided.

### `test_codebase_intelligence_agent.py`
*Provides function(s): create_sample_project, main.*

- **FUNC** `create_sample_project(root)` (L9-L40) — No description provided.
- **FUNC** `main()` (L43-L101) — No description provided.

### `test_email_response_agent.py`
*Configuration / script module (test_email_response_agent).*

- **VAR** `email` (L9): `'\nSubject: ETL Job Failure\n\nGood morning,\n\nTh`
- **VAR** `investigation` (L28): `'\nThe ETL job failed because the expected supplie`
- **VAR** `result` (L42): `draft_email_response(email=email, category='ETL_Jo`

### `test_email_sender.py`
*Tests for the report email adapter.*

- **FUNC** `_pdf(tmp_path)` (L12-L15) — No description provided.
- **FUNC** `test_send_report_email_forwards_message(monkeypatch, tmp_path)` (L18-L46) — No description provided.
- **FUNC** `test_send_report_email_raises_when_transport_fails(monkeypatch, tmp_path)` (L49-L60) — No description provided.

### `test_email_workflow.py`
*Configuration / script module (test_email_workflow).*

- **VAR** `projects` (L9): `{'Supplier_ETL': {'location': 'C:\\Projects\\Suppl`
- **VAR** `email` (L37): `'\nSubject: Supplier ETL Job Failed\n\nThe supplie`
- **VAR** `logs_by_project` (L51): `{'Supplier_ETL': ['2026-12-03 05:00:01 INFO Starti`
- **VAR** `result` (L67): `process_email(email=email, projects=projects, logs`
- **VAR** `draft` (L95): `result.get('email_response', {})`

### `test_email_workflow_contract.py`
*Regression tests for the project metadata handed to triage agents.*

- **CLASS** `FakeAccess` (L9-L10) — Stands in for RemoteProjectAccess: deliberately not JSON serialisable.
- **FUNC** `test_triage_strips_access_before_log_investigation()` (L13-L45) — No description provided.
- **FUNC** `test_triage_still_passes_local_project_fields()` (L48-L72) — No description provided.

### `test_isolated_workspace_manager.py`
*Provides function(s): main.*

- **FUNC** `main()` (L8-L102) — No description provided.

### `test_local_project_access.py`
*Tests for local project read access limits.*

- **FUNC** `test_reads_file_when_under_limit(tmp_path)` (L8-L12) — No description provided.
- **FUNC** `test_rejects_file_over_limit(tmp_path)` (L15-L22) — No description provided.
- **FUNC** `test_no_limit_reads_large_file(tmp_path)` (L25-L29) — No description provided.
- **FUNC** `test_rejects_path_escape(tmp_path)` (L32-L36) — No description provided.

### `test_log_health_pdf.py`
*Tests for the log-health normaliser and PDF field mapping.*

- **VAR** `PROJECT` (L13): `'STTT ETL'`
- **VAR** `DEGRADED` (L14): `{'status': 'DEGRADED', 'summary': 'Errors rising.'`
- **FUNC** `_normalise(payload, name)` (L22-L24) — No description provided.
- **FUNC** `test_agent_shape_maps_signals_and_action()` (L27-L32) — No description provided.
- **FUNC** `test_placeholder_action_is_dropped()` (L35-L46) — No description provided.
- **FUNC** `test_canonical_fields_still_work()` (L49-L60) — No description provided.
- **FUNC** `test_summary_includes_top_action_for_warning()` (L63-L67) — No description provided.
- **FUNC** `test_pdf_builds_with_findings(tmp_path)` (L70-L78) — No description provided.

### `test_log_investigation_agent.py`
*Configuration / script module (test_log_investigation_agent).*

- **VAR** `email` (L5): `'\nSubject: Supplier ETL Job Failed\n\nThe supplie`
- **VAR** `category` (L13): `'ETL_Job_Failure'`
- **VAR** `project` (L15): `{'name': 'Supplier_ETL', 'description': 'Processes`
- **VAR** `logs` (L20): `['2026-12-03 05:00:01 INFO Starting Supplier ETL j`
- **VAR** `result` (L30): `investigate_issue(email=email, category=category, `

### `test_maintenance_planning_agent.py`
*Configuration / script module (test_maintenance_planning_agent).*

- **VAR** `email` (L5): `'\nSubject: Supplier ETL Job Failed\n\nThe supplie`
- **VAR** `category` (L13): `'ETL_Job_Failure'`
- **VAR** `project` (L15): `{'name': 'Supplier_ETL', 'location': 'C:\\Projects`
- **VAR** `investigation` (L21): `{'issue_summary': 'The Supplier ETL job failed bec`
- **VAR** `result` (L46): `create_maintenance_plan(email=email, category=cate`
- **VAR** `plan` (L53): `result['maintenance_plan']`

### `test_maintenance_reporting_agent.py`
*Configuration / script module (test_maintenance_reporting_agent).*

- **VAR** `email` (L5): `'\nSubject: Incorrect invoice total\n\nThe invoice`
- **VAR** `category` (L12): `'App_Logic_Change'`
- **VAR** `project` (L14): `{'name': 'Invoice_Calculator', 'location': 'isolat`
- **VAR** `codebase_investigation` (L20): `{'files_inspected': ['calculator.py'], 'investigat`
- **VAR** `maintenance_plan` (L31): `{'code_change_required': True, 'decision_reason': `
- **VAR** `plan_evaluation` (L48): `{'decision': 'APPROVE', 'implementation_allowed': `
- **VAR** `workspace_result` (L56): `{'status': 'created', 'workspace_path': 'isolated_`
- **VAR** `modification_result` (L61): `{'status': 'completed', 'files_modified': [{'file'`
- **VAR** `repair_result` (L73): `{'status': 'success', 'reason': 'All tests passed.`
- **VAR** `result` (L89): `create_maintenance_report(email=email, category=ca`
- **VAR** `report` (L101): `result['report']`

### `test_maintenance_workflow.py`
*Manual end-to-end check of the full maintenance workflow.*

- **VAR** `BASE_DIR` (L12): `Path(__file__).resolve().parent`
- **FUNC** `main()` (L15-L91) — No description provided.

### `test_maintenance_workflow_code_defect.py`
*Configuration / script module (test_maintenance_workflow_code_defect).*

- **VAR** `temporary_directory` (L14): `tempfile.TemporaryDirectory()`
- **VAR** `base_path` (L16): `Path(temporary_directory.name)`
- **VAR** `project_path` (L18): `base_path / 'Invoice_Calculator'`
- **VAR** `workspace_root` (L21): `base_path / 'maintenance_workspaces'`
- **VAR** `calculator_code` (L27): `'\ndef calculate_total(price, quantity):\n    retu`
- **VAR** `test_code` (L40): `'\nfrom calculator import calculate_total\n\n\ndef`
- **VAR** `email` (L80): `'\nSubject: Incorrect invoice calculation\n\nThe I`
- **VAR** `projects` (L98): `{'Invoice_Calculator': {'location': str(project_pa`
- **VAR** `logs_by_project` (L109): `{'Invoice_Calculator': '\n    2026-12-03 09:00:00 `
- **VAR** `result` (L126): `process_maintenance_email(approval_callback=lambda`
- **VAR** `original_code` (L212): `(project_path / 'calculator.py').read_text(encodin`
- **VAR** `project_result` (L236): `result['project_results'][0]`

### `test_plan_evaluation_agent.py`
*Configuration / script module (test_plan_evaluation_agent).*

- **VAR** `email` (L6): `'\nSubject: Supplier ETL Job Failed\n\nThe supplie`
- **VAR** `category` (L14): `'ETL_Job_Failure'`
- **VAR** `project` (L16): `{'name': 'Supplier_ETL', 'location': 'C:\\Projects`
- **VAR** `investigation` (L22): `{'issue_summary': 'The Supplier ETL job failed bec`
- **VAR** `plan_result` (L47): `create_maintenance_plan(email=email, category=cate`
- **VAR** `maintenance_plan` (L54): `plan_result['maintenance_plan']`
- **VAR** `evaluation_result` (L60): `evaluate_maintenance_plan(email=email, category=ca`
- **VAR** `evaluation` (L68): `evaluation_result['evaluation']`

### `test_production_api.py`
*Manual API smoke check.*

- **FUNC** `main()` (L13-L24) — No description provided.

### `test_production_endpoints.py`
*Manual endpoint explorer.*

- **VAR** `DEFAULT_PROJECT_ID` (L16): `'sttt'`
- **FUNC** `main()` (L19-L40) — No description provided.

### `test_project_matching_agent.py`
*Configuration / script module (test_project_matching_agent).*

- **VAR** `projects` (L5): `{'Supplier_ETL': {'location': 'C:/Projects/Supplie`
- **VAR** `test_emails` (L21): `[{'name': 'Single project match', 'email': '\n    `

### `test_project_matching_empty.py`
*Tests for the empty-project-registry case in project matching.*

- **VAR** `NO_MATCH` (L8): `{'matched_projects': [], 'project_details': {}, 's`
- **FUNC** `test_empty_registry_returns_no_match_without_calling_the_model()` (L15-L20) — No description provided.
- **FUNC** `test_missing_registry_returns_no_match()` (L23-L28) — No description provided.

### `test_provider_routing.py`
*Tests for provider dispatch and provider threading through the workflows.*

- **FUNC** `test_classify_email_routes_to_openai()` (L10-L17) — No description provided.
- **FUNC** `test_classify_email_routes_to_gemini_case_insensitively()` (L20-L27) — No description provided.
- **FUNC** `test_classify_email_defaults_to_openai()` (L30-L34) — No description provided.
- **FUNC** `test_classify_email_rejects_unknown_provider()` (L37-L42) — No description provided.
- **FUNC** `test_triage_threads_provider_to_classification_and_drafting()` (L45-L62) — No description provided.
- **FUNC** `test_maintenance_threads_provider_to_classification()` (L65-L84) — No description provided.

### `test_rag_maintenance_paths.py`
*Tests for pipeline script resolution in rag_maintenance.*

- **FUNC** `test_resolves_scripts_from_rag_prep(tmp_path)` (L8-L15) — No description provided.
- **FUNC** `test_prefers_root_script(tmp_path)` (L18-L26) — No description provided.
- **FUNC** `test_missing_script_reports_both_locations(tmp_path)` (L29-L35) — No description provided.
- **FUNC** `test_scripts_dir_can_be_disabled(tmp_path)` (L38-L45) — No description provided.

### `test_remote_investigation_flow.py`
*Provides function(s): _fake_api, test_remote_read_repository_map_uses_api, test_remote_repository_map_prefers_the_project_map, test_remote_repository_map_match_is_case_insensitive.*

- **FUNC** `_fake_api()` (L9-L24) — No description provided.
- **FUNC** `test_remote_read_repository_map_uses_api()` (L27-L31) — No description provided.
- **FUNC** `test_remote_repository_map_prefers_the_project_map()` (L34-L52) — No description provided.
- **FUNC** `test_remote_repository_map_match_is_case_insensitive()` (L55-L64) — No description provided.
- **FUNC** `test_remote_repository_map_is_marked_generated_when_missing()` (L67-L76) — No description provided.
- **FUNC** `test_remote_repository_map_falls_back_when_fetch_fails()` (L79-L93) — No description provided.
- **FUNC** `test_remote_read_source_file_enforces_size_limit()` (L96-L104) — No description provided.
- **FUNC** `test_remote_read_source_file_rejects_non_python()` (L107-L113) — No description provided.
- **FUNC** `test_investigate_codebase_accepts_remote_project(mock_openai)` (L117-L150) — No description provided.

### `test_repair_orchestrator.py`
*Provides function(s): main.*

- **FUNC** `main()` (L12-L131) — No description provided.

### `test_repo_map_and_config.py`
*Tests for repository-map scoping and shipped configuration files.*

- **VAR** `BASE_DIR` (L8): `Path(__file__).resolve().parent`
- **FUNC** `_read_map(root)` (L11-L12) — No description provided.
- **FUNC** `test_skips_excluded_directories_inside_the_root(tmp_path)` (L15-L24) — No description provided.
- **FUNC** `test_indexes_a_root_that_sits_under_an_excluded_directory(tmp_path)` (L27-L34) — No description provided.
- **FUNC** `test_example_reporter_config_is_valid_and_sanitised()` (L37-L46) — No description provided.
- **FUNC** `test_helpme_points_at_the_generated_map()` (L49-L54) — No description provided.

### `test_requirements.py`
*Tests for the split dependency files (requirements.txt / lockfile).*

- **VAR** `BASE_DIR` (L6): `Path(__file__).resolve().parent`
- **VAR** `RUNTIME` (L8): `{'openai', 'google-genai', 'python-dotenv', 'chrom`
- **VAR** `UNUSED` (L21): `['torch', 'transformers', 'accelerate', 'peft', 'd`
- **FUNC** `_canon(name)` (L39-L40) — No description provided.
- **FUNC** `_entries(filename)` (L43-L51) — Yield (canonical name, raw specifier) for requirement lines.
- **FUNC** `test_runtime_requirements_cover_the_direct_imports_and_are_bounded()` (L54-L59) — No description provided.
- **FUNC** `test_dev_requirements_extend_the_runtime_set()` (L62-L67) — No description provided.
- **FUNC** `test_lockfile_pins_every_direct_dependency_with_an_exact_version()` (L70-L76) — No description provided.
- **FUNC** `test_lockfile_excludes_retired_heavy_packages()` (L79-L83) — No description provided.
- **FUNC** `test_lockfile_and_runtime_files_do_not_reference_live_secrets()` (L86-L90) — No description provided.

### `test_workflow_result_formatting.py`
*Tests for parsing triage and maintenance results into the GUI panes.*

- **VAR** `TRIAGE` (L10): `{'status': 'completed', 'category': 'Data Issue', `
- **VAR** `MAINTENANCE` (L21): `{'status': 'completed', 'email_category': 'Data Is`
- **FUNC** `test_maintenance_category_uses_email_category()` (L39-L42) — No description provided.
- **FUNC** `test_matched_projects_render_as_names()` (L45-L48) — No description provided.
- **FUNC** `test_maintenance_draft_is_parsed_per_project()` (L51-L57) — No description provided.
- **FUNC** `test_triage_draft_is_unchanged()` (L60-L63) — No description provided.
- **FUNC** `test_multiple_project_drafts_are_all_shown()` (L66-L78) — No description provided.
- **FUNC** `test_no_match_shows_the_reason_instead_of_raw_json()` (L81-L89) — No description provided.
- **FUNC** `test_unknown_shape_falls_back_to_json()` (L92-L95) — No description provided.
- **FUNC** `test_format_draft_handles_strings_and_empty_values()` (L98-L101) — No description provided.

### `workflow_studio.py`
*Defines ApprovalDialog, EmailFetchWorker, LogHealthWorker and 5 function(s).*

- **VAR** `CONFIG_PATH` (L41): `Path('workflow_ui_config.json')`
- **VAR** `DEFAULT_CONFIG` (L43): `{'provider': 'openai', 'openai_model': os.getenv('`
- **VAR** `SAMPLE_EMAIL` (L55): `"Subject: Supplier ETL Job Failed\n\nGood morning,`
- **VAR** `STYLESHEET` (L141): `'\nQMainWindow, QWidget {\n    background-color: #`
- **CLASS** `ApprovalDialog(QDialog)` (L248-L289) — Modal human-in-the-loop gate for maintenance_workflow.py.
  - Method `__init__(self, project_name, plan, evaluation, parent)` (L251-L289) — No description provided.
- **CLASS** `EmailFetchWorker(QObject)` (L292-L306) — No description provided.
  - Attributes: `fetched, failed`
  - Method `__init__(self, days, max_items)` (L296-L299) — No description provided.
  - Method `run(self)` (L301-L306) — No description provided.
- **CLASS** `LogHealthWorker(QObject)` (L309-L374) — No description provided.
  - Attributes: `finished, failed`
  - Method `__init__(self, projects, logs_by_project, provider, api_url, api_key)` (L313-L326) — No description provided.
  - Method `run(self)` (L328-L374) — No description provided.
- **CLASS** `ApiTestWorker(QObject)` (L377-L411) — No description provided.
  - Attributes: `finished, failed`
  - Method `__init__(self, base_url, api_key)` (L381-L384) — No description provided.
  - Method `run(self)` (L386-L411) — No description provided.
- **CLASS** `ApiProjectsWorker(QObject)` (L414-L435) — No description provided.
  - Attributes: `finished, failed`
  - Method `__init__(self, base_url, api_key)` (L418-L421) — No description provided.
  - Method `run(self)` (L423-L435) — No description provided.
- **CLASS** `WorkflowWorker(QObject)` (L438-L525) — No description provided.
  - Attributes: `finished, failed, approval_requested`
  - Method `__init__(self, mode, email, projects, logs_by_project, workspace_root, provider, api_url, api_key)` (L443-L464) — No description provided.
  - Method `set_approval_decision(self, approved)` (L466-L468) — No description provided.
  - Method `_approval_callback(self, project_name, maintenance_plan, plan_evaluation)` (L470-L481) — No description provided.
  - Method `_build_api_client(self)` (L483-L491) — No description provided.
  - Method `run(self)` (L493-L525) — No description provided.
- **CLASS** `WorkflowStudio(QMainWindow)` (L528-L1199) — No description provided.
  - Method `__init__(self)` (L529-L547) — No description provided.
  - Method `_build_ui(self)` (L549-L780) — No description provided.
  - Method `_set_status(self, text, badge_name)` (L782-L786) — No description provided.
  - Method `_browse_workspace(self)` (L788-L795) — No description provided.
  - Method `_load_config(self)` (L797-L824) — No description provided.
  - Method `_apply_env_vars(self)` (L826-L834) — No description provided.
  - Method `_save_config(self)` (L836-L859) — No description provided.
  - Method `_fetch_emails(self)` (L863-L880) — No description provided.
  - Method `_on_emails_fetched(self, emails)` (L882-L902) — No description provided.
  - Method `_on_email_selected(self, combo_index)` (L904-L907) — No description provided.
  - Method `_load_email_into_editor(self, msg_idx)` (L909-L911) — No description provided.
  - Method `_on_email_fetch_failed(self, error_trace)` (L913-L922) — No description provided.
  - Method `_test_api_connection(self)` (L926-L951) — No description provided.
  - Method `_on_api_test_finished(self, result)` (L953-L975) — No description provided.
  - Method `_on_api_test_failed(self, error_trace)` (L977-L985) — No description provided.
  - Method `_load_projects_from_api(self)` (L987-L1012) — No description provided.
  - Method `_on_api_projects_loaded(self, api_projects)` (L1014-L1047) — No description provided.
  - Method `_on_api_projects_failed(self, error_trace)` (L1049-L1057) — No description provided.
  - Method `_check_log_health(self)` (L1061-L1088) — No description provided.
  - Method `_on_log_health_finished(self, report)` (L1090-L1097) — No description provided.
  - Method `_on_log_health_failed(self, error_trace)` (L1099-L1107) — No description provided.
  - Method `_run_workflow(self)` (L1111-L1152) — No description provided.
  - Method `_handle_approval_prompt(self, project_name, plan, evaluation)` (L1154-L1160) — No description provided.
  - Method `_on_workflow_finished(self, result)` (L1162-L1184) — No description provided.
  - Method `_on_workflow_failed(self, error_trace)` (L1186-L1195) — No description provided.
  - Method `_copy_response(self)` (L1197-L1199) — No description provided.
- **FUNC** `format_workflow_category(result)` (L65-L72) — Category label for both triage and maintenance results.
- **FUNC** `format_matched_projects(result)` (L75-L92) — Render matched projects as names, whichever list shape the workflow used.
- **FUNC** `format_draft(draft)` (L95-L109) — Render one drafted reply (`subject` + `response`/`body`).
- **FUNC** `format_workflow_draft(result)` (L112-L139) — Draft pane text for triage (`email_response`) or maintenance (`email_responses`).
- **FUNC** `main()` (L1202-L1208) — No description provided.

---

## 3. Logic & Execution Breakdown (Inspect After Selecting Target)

### `automated_test_runner.py`
- `run_tests` (L17-L112): **Flow:** branching, error-handling | **Calls:** `resolve, FileNotFoundError, ValueError, run, Path, exists` | Raises: `FileNotFoundError, ValueError`

### `code_modification_agent.py`
- `calculate_sha256` (L57-L62): **Flow:** branching | **Calls:** `hexdigest, encode, sha256`
- `resolve_workspace_file` (L65-L109): **Flow:** branching, iteration, error-handling | **Calls:** `resolve, Path, is_absolute, ValueError, is_symlink, relative_to` | Raises: `ValueError, FileNotFoundError, PermissionError`
- `read_affected_files` (L116-L151): **Flow:** iteration, branching | **Calls:** `resolve_workspace_file, read_bytes, decode, append, lower, ValueError` | Raises: `ValueError`
- `extract_functions` (L158-L205): **Flow:** iteration, branching | **Calls:** `parse, visit_scope, dump`
- `resolve_approved_functions` (L208-L269): **Flow:** iteration, branching | **Calls:** `extract_functions, strip, add, ValueError, PermissionError, split` | Raises: `ValueError, PermissionError`
- `structural_fingerprint` (L276-L333): **Flow:** iteration, branching | **Calls:** `parse, mask_scope, dump, Expr, Constant`
- `validate_function_changes` (L336-L413): **Flow:** iteration, branching | **Calls:** `extract_functions, resolve_approved_functions, structural_fingerprint, sorted, PermissionError, get` | Raises: `PermissionError`
- `extract_imports` (L420-L428): **Flow:** sequential | **Calls:** `parse, dump, walk`
- `validate_import_changes` (L431-L460): **Flow:** iteration, branching | **Calls:** `extract_imports, items, get, PermissionError` | Raises: `PermissionError`
- `validate_python_syntax` (L463-L472): **Flow:** error-handling | **Calls:** `parse, ValueError` | Raises: `ValueError`
- `stage_file` (L479-L514): **Flow:** error-handling, context/I-O, branching | **Calls:** `mkstemp, chmod, Path, fdopen, write, flush`
- `atomic_restore` (L517-L533): **Flow:** error-handling, branching | **Calls:** `stage_file, replace, exists, unlink`
- `modify_project_code` (L540-L966): **Flow:** branching, iteration, error-handling | **Calls:** `Path, is_symlink, resolve, get, read_affected_files, OpenAI` | Raises: `TypeError, PermissionError, FileNotFoundError, ValueError, RuntimeError`

### `codebase_intelligence_agent.py`
- `read_repository_map` (L62-L82): **Flow:** branching | **Calls:** `hasattr, read_text, read_repository_map, Path, exists, FileNotFoundError` | Raises: `FileNotFoundError`
- `read_source_file` (L88-L127): **Flow:** branching | **Calls:** `hasattr, resolve, read_text, read_source_file, is_relative_to, ValueError` | Raises: `ValueError, FileNotFoundError`
- `investigate_codebase` (L131-L296): **Flow:** branching, iteration, error-handling | **Calls:** `get, read_repository_map, OpenAI, create, loads, append`

### `data_prep/check_splits.py`
- `load_records` (L12-L20): **Flow:** context/I-O, iteration, branching | **Calls:** `open, strip, append, loads`

### `data_prep/inspect_dataset.py`
- `inspect_dataset` (L9-L94): **Flow:** branching, context/I-O, iteration, error-handling | **Calls:** `defaultdict, Counter, most_common, exists, FileNotFoundError, open` | Raises: `FileNotFoundError, ValueError`

### `e2e_smoke.py`
- `_capture` (L72-L77): **Flow:** context/I-O | **Calls:** `open, write, redirect_stdout, func`
- `_brief` (L80-L82): **Flow:** branching | **Calls:** `join, split`
- `stage_environment` (L85-L108): **Flow:** branching | **Calls:** `ProductionAPIClient, health, load_workflow_projects, RuntimeError, get, getenv` | Raises: `RuntimeError`
- `stage_imports` (L111-L138): **Flow:** iteration, branching, error-handling | **Calls:** `sorted, glob, RuntimeError, startswith, parse, import_module` | Raises: `RuntimeError`
- `stage_api_data` (L141-L165): **Flow:** branching | **Calls:** `get_files, read_repository_map, collect_project_logs_via_api, format_for_agent, startswith, RuntimeError` | Raises: `RuntimeError`
- `stage_rag` (L168-L175): **Flow:** branching | **Calls:** `retrieve_similar_emails, RuntimeError, type` | Raises: `RuntimeError`
- `stage_mail_read` (L178-L187): **Flow:** branching | **Calls:** `fetch_recent_emails, join, _brief, get`
- `stage_triage` (L190-L219): **Flow:** branching | **Calls:** `_capture, join, get, RuntimeError, process_email` | Raises: `RuntimeError`
- `stage_maintenance` (L222-L254): **Flow:** branching | **Calls:** `_capture, join, get, RuntimeError, process_maintenance_email` | Raises: `RuntimeError`
- `stage_log_health` (L257-L289): **Flow:** branching | **Calls:** `_capture, normalize_health_report, build_pdf_report, get, RuntimeError, items` | Raises: `RuntimeError`
- `stage_email` (L292-L309): **Flow:** branching | **Calls:** `send_report_email, getenv, RuntimeError` | Raises: `RuntimeError`
- `stage_gui` (L312-L352): **Flow:** branching | **Calls:** `WorkflowStudio, _on_workflow_finished, toPlainText, close, instance, QApplication` | Raises: `RuntimeError`
- `main` (L369-L428): **Flow:** error-handling, iteration, branching | **Calls:** `ArgumentParser, add_argument, parse_args, perf_counter, get, append`

### `email_classifier_rag.py`
- `build_prompt` (L67-L98): **Flow:** iteration, branching | **Calls:** `join, append, dumps`
- `validate_result` (L105-L116): **Flow:** branching | **Calls:** `loads, get, ValueError` | Raises: `ValueError`
- `classify_with_openai` (L123-L170): **Flow:** branching | **Calls:** `OpenAI, build_prompt, perf_counter, create, validate_result, round`
- `classify_with_gemini` (L177-L226): **Flow:** branching | **Calls:** `Client, build_prompt, perf_counter, generate_content, validate_result, round`
- `classify_email` (L233-L247): **Flow:** branching | **Calls:** `lower, ValueError, classify_with_openai, classify_with_gemini, strip` | Raises: `ValueError`

### `email_reader.py`
- `fetch_recent_emails` (L39-L45): **Flow:** context/I-O | **Calls:** `_fetch`
- `format_email_for_editor` (L48-L56): **Flow:** iteration, branching | **Calls:** `strip, join, append, get`
- `send_email` (L59-L68): **Flow:** context/I-O | **Calls:** `send_email`
- `reply_to_email` (L71-L99): **Flow:** error-handling, branching, context/I-O | **Calls:** `get, info, ValueError, get_message, reply, error` | Raises: `ValueError, LookupError, RuntimeError`

### `email_response_agent.py`
- `build_response_prompt` (L55-L80): **Flow:** sequential | **Calls:** `dumps`
- `draft_with_openai` (L87-L121): **Flow:** sequential | **Calls:** `OpenAI, create, loads`
- `draft_with_gemini` (L128-L158): **Flow:** sequential | **Calls:** `Client, generate_content, loads, getenv, GenerateContentConfig`
- `draft_email_response` (L165-L198): **Flow:** branching | **Calls:** `build_response_prompt, lower, draft_with_openai, draft_with_gemini, ValueError` | Raises: `ValueError`

### `email_sender.py`
- `send_report_email` (L14-L40): **Flow:** branching | **Calls:** `send_email, RuntimeError` | Raises: `RuntimeError`

### `email_workflow.py`
- `process_email` (L9-L113): **Flow:** branching, iteration | **Calls:** `retrieve_similar_emails, classify_email, match_projects, join, draft_email_response, get`

### `isolated_workspace_manager.py`
- `is_within_directory` (L67-L74): **Flow:** error-handling | **Calls:** `relative_to, resolve, Path`
- `is_sensitive_file` (L77-L95): **Flow:** branching | **Calls:** `lower, Path, startswith, any`
- `calculate_sha256` (L98-L107): **Flow:** context/I-O, iteration | **Calls:** `sha256, hexdigest, open, iter, update, read`
- `create_isolated_workspace` (L110-L412): **Flow:** branching, error-handling, iteration, context/I-O | **Calls:** `expanduser, is_symlink, resolve, is_within_directory, exists, mkdir` | Raises: `PermissionError, FileNotFoundError, TypeError, ValueError, FileExistsError, RuntimeError`

### `log_health_agent.py`
- `collect_project_logs` (L27-L80): **Flow:** iteration, branching, error-handling | **Calls:** `fromkeys, get, strip, append, Path, exists`
- `_assess_single_project_openai` (L83-L100): **Flow:** sequential | **Calls:** `OpenAI, dumps, create, strip, loads, getenv`
- `_assess_single_project_gemini` (L103-L123): **Flow:** sequential | **Calls:** `Client, dumps, generate_content, strip, loads, getenv`
- `check_all_projects_health` (L126-L169): **Flow:** iteration, branching, error-handling | **Calls:** `collect_project_logs, lower, items, get, setdefault, strip`
- `format_health_report_text` (L172-L191): **Flow:** branching, iteration | **Calls:** `get, items, join, append`

### `log_health_pdf.py`
- `_esc` (L44-L45): **Flow:** branching | **Calls:** `escape`
- `_normalise_status` (L48-L55): **Flow:** branching, iteration | **Calls:** `upper, items, strip`
- `_pick` (L58-L62): **Flow:** iteration, branching | **Calls:** `none`
- `_as_list` (L65-L88): **Flow:** branching, iteration | **Calls:** `strip, splitlines, items, append, _pick, dumps`
- `_drop_no_action` (L91-L98): **Flow:** iteration, branching | **Calls:** `lower, append, rstrip, strip`
- `normalize_health_report` (L102-L164): **Flow:** branching, iteration | **Calls:** `items, _normalise_status, _pick, _as_list, _drop_no_action, get`
- `overall_status` (L167-L175): **Flow:** branching | **Calls:** `all, values`
- `status_count` (L178-L179): **Flow:** sequential | **Calls:** `sum, values`
- `build_deterministic_summary` (L183-L229): **Flow:** branching, iteration | **Calls:** `status_count, values, join, append, items, add`
- `gemini_polish_summary` (L233-L279): **Flow:** branching | **Calls:** `Client, generate_content, strip, RuntimeError, items, dumps` | Raises: `RuntimeError`
- `build_pdf_report` (L283-L515): **Flow:** branching, iteration | **Calls:** `mkdir, overall_status, getSampleStyleSheet, ParagraphStyle, SimpleDocTemplate, Table`

### `log_health_reporter.py`
- `_resolve_env` (L45-L54): **Flow:** branching | **Calls:** `startswith, getenv, _resolve_env, items`
- `load_config` (L57-L64): **Flow:** branching | **Calls:** `loads, _resolve_env, exists, FileNotFoundError, read_text` | Raises: `FileNotFoundError`
- `_defaults` (L67-L93): **Flow:** sequential | **Calls:** `setdefault, getenv`
- `_load_state` (L97-L103): **Flow:** branching, error-handling | **Calls:** `exists, loads, read_text`
- `_save_state` (L106-L108): **Flow:** sequential | **Calls:** `mkdir, write_text, dumps`
- `_build_project_registry` (L112-L142): **Flow:** branching, error-handling, context/I-O, iteration | **Calls:** `get, Path, exists, update, warning, items`
- `_collect_logs` (L145-L195): **Flow:** branching, error-handling, iteration | **Calls:** `warning, ProductionAPIClient, items, close, get, error`
- `_send_email` (L199-L210): **Flow:** sequential | **Calls:** `send_report_email, get`
- `run_once` (L214-L334): **Flow:** branching, error-handling, iteration | **Calls:** `now, info, _build_project_registry, _collect_logs, normalize_health_report, max`
- `_stop_handler` (L338-L341): **Flow:** sequential | **Calls:** `info`
- `run_forever` (L344-L392): **Flow:** branching, iteration, error-handling | **Calls:** `timedelta, resolve, _load_state, get, now, info` | Raises: `ValueError`
- `_build_arg_parser` (L396-L404): **Flow:** sequential | **Calls:** `ArgumentParser, add_argument`
- `main` (L407-L443): **Flow:** branching, error-handling | **Calls:** `parse_args, basicConfig, _defaults, resolve, mkdir, FileHandler`

### `log_investigation_agent.py`
- `investigate_issue` (L44-L132): **Flow:** sequential | **Calls:** `OpenAI, create, loads, dumps`

### `maintenance_planning_agent.py`
- `create_maintenance_plan` (L39-L189): **Flow:** sequential | **Calls:** `OpenAI, create, loads, get, dumps`

### `maintenance_reporting_agent.py`
- `create_maintenance_report` (L47-L218): **Flow:** sequential | **Calls:** `OpenAI, create, loads, get, dumps`

### `maintenance_workflow.py`
- `normalize_evaluation` (L23-L65): **Flow:** branching, iteration | **Calls:** `upper, get, setdefault`
- `normalize_maintenance_plan` (L68-L93): **Flow:** branching, iteration | **Calls:** `ValueError, get` | Raises: `ValueError`
- `request_human_approval` (L96-L189): **Flow:** iteration, error-handling, branching | **Calls:** `get, approval_callback, lower, strip, input`
- `process_maintenance_email` (L192-L755): **Flow:** branching, iteration, error-handling | **Calls:** `retrieve_similar_emails, classify_email, match_projects, get, append, all` | Raises: `ValueError`

### `o365_fetch.py`
- `fetch_recent_emails` (L63-L109): **Flow:** branching, context/I-O, error-handling, iteration | **Calls:** `strftime, info, append, join, min, now` | Raises: `EmailFetchError`
- `format_email_for_editor` (L112-L120): **Flow:** iteration, branching | **Calls:** `strip, join, append, get`
- `_token_name` (L125-L133): **Flow:** branching | **Calls:** `strip, EmailFetchError, getenv` | Raises: `EmailFetchError`
- `_token_location` (L136-L148): **Flow:** branching | **Calls:** `Path, is_absolute, is_dir, _token_name, EmailFetchError, getenv` | Raises: `EmailFetchError`
- `_get_account` (L151-L162): **Flow:** branching | **Calls:** `_token_location, FileSystemTokenBackend, Account, getenv, EmailFetchError` | Raises: `EmailFetchError`
- `_quote` (L165-L166): **Flow:** sequential | **Calls:** `replace`
- `_folder_id` (L169-L184): **Flow:** branching, iteration | **Calls:** `strip, EmailFetchError, lower, json, split, get` | Raises: `EmailFetchError`
- `_person` (L187-L189): **Flow:** sequential | **Calls:** `get`
- `_display` (L192-L195): **Flow:** branching | **Calls:** `lower`
- `_clean` (L198-L201): **Flow:** sequential | **Calls:** `replace, sub, strip`
- `_to_dict` (L204-L226): **Flow:** branching | **Calls:** `_person, get, _clean, astimezone, _display, join`

### `o365_send.py`
- `_token_name` (L32-L40): **Flow:** branching | **Calls:** `strip, RuntimeError, getenv` | Raises: `RuntimeError`
- `_get_account` (L43-L62): **Flow:** branching | **Calls:** `Path, is_dir, _token_name, is_absolute, RuntimeError, FileSystemTokenBackend` | Raises: `RuntimeError`
- `_split` (L65-L69): **Flow:** branching | **Calls:** `strip, split`
- `send_email` (L72-L98): **Flow:** error-handling, branching | **Calls:** `new_message, add, info, FileNotFoundError, _split, save_draft` | Raises: `FileNotFoundError, RuntimeError`

### `plan_evaluation_agent.py`
- `evaluate_maintenance_plan` (L55-L161): **Flow:** sequential | **Calls:** `OpenAI, create, loads, get, dumps`

### `production_api_client.py`
- `ProductionAPIClient.__init__` (L50-L60): **Flow:** branching | **Calls:** `rstrip, update, getenv, ValueError, Session` | Raises: `ValueError`
- `ProductionAPIClient._get` (L63-L74): **Flow:** error-handling, branching | **Calls:** `get, ProductionAPIError, json` | Raises: `ProductionAPIError`
- `ProductionAPIClient.health` (L77-L78): **Flow:** sequential | **Calls:** `_get`
- `ProductionAPIClient.whoami` (L80-L81): **Flow:** sequential | **Calls:** `_get`
- `ProductionAPIClient.get_projects_raw` (L83-L85): **Flow:** sequential | **Calls:** `_get`
- `ProductionAPIClient.get_projects` (L87-L89): **Flow:** sequential | **Calls:** `_normalize_project_list, get_projects_raw`
- `ProductionAPIClient.get_summary` (L91-L92): **Flow:** sequential | **Calls:** `_get`
- `ProductionAPIClient.get_files` (L94-L95): **Flow:** sequential | **Calls:** `_get`
- `ProductionAPIClient.get_file` (L98-L104): **Flow:** branching | **Calls:** `_get`
- `ProductionAPIClient.get_file_text` (L106-L124): **Flow:** iteration, branching | **Calls:** `join, get_file, get, append, ProductionAPIError` | Raises: `ProductionAPIError`
- `ProductionAPIClient.get_logs` (L127-L133): **Flow:** branching | **Calls:** `_get, min`
- `ProductionAPIClient.get_errors` (L135-L139): **Flow:** branching | **Calls:** `_get, min`
- `ProductionAPIClient.get_dependencies` (L141-L142): **Flow:** sequential | **Calls:** `_get`
- `ProductionAPIClient.close` (L144-L145): **Flow:** sequential | **Calls:** `close`
- `ProductionAPIClient.__enter__` (L147-L148): **Flow:** sequential | **Calls:** `none`
- `ProductionAPIClient.__exit__` (L150-L151): **Flow:** sequential | **Calls:** `close`
- `_normalize_project_list` (L9-L46): **Flow:** branching, iteration | **Calls:** `append, get, extend, values`

### `project_access.py`
- `LocalProjectAccess.__init__` (L39-L40): **Flow:** sequential | **Calls:** `resolve, Path`
- `LocalProjectAccess.read_repository_map` (L42-L46): **Flow:** branching | **Calls:** `read_text, exists, ProjectAccessError` | Raises: `ProjectAccessError`
- `LocalProjectAccess.read_source_file` (L48-L60): **Flow:** error-handling, branching | **Calls:** `resolve, read_text, relative_to, is_file, ProjectAccessError, stat` | Raises: `ProjectAccessError`
- `RemoteProjectAccess.__init__` (L66-L69): **Flow:** sequential | **Calls:** `none`
- `RemoteProjectAccess.summary` (L71-L74): **Flow:** branching | **Calls:** `get_summary`
- `RemoteProjectAccess.list_source_files` (L76-L78): **Flow:** sequential | **Calls:** `get_files`
- `RemoteProjectAccess.read_repository_map` (L80-L106): **Flow:** branching, error-handling | **Calls:** `get, _find_repository_map, _synthesize_repository_map, list_source_files, get_file_text, warning`
- `RemoteProjectAccess._synthesize_repository_map` (L108-L130): **Flow:** branching, iteration | **Calls:** `summary, get, join, append`
- `RemoteProjectAccess.read_source_file` (L132-L133): **Flow:** branching | **Calls:** `get_file_text`
- `_find_repository_map` (L13-L29): **Flow:** iteration, branching | **Calls:** `strip, startswith, lstrip, normalised, get, lower`

### `project_matching_agent.py`
- `match_projects` (L33-L117): **Flow:** branching | **Calls:** `OpenAI, create, loads, get, items, dumps`

### `project_registry_client.py`
- `load_workflow_projects` (L5-L17): **Flow:** iteration, branching | **Calls:** `get_projects, get, RemoteProjectAccess`

### `rag_maintenance.py`
- `RAGMaintenanceManager.__init__` (L23-L39): **Flow:** branching | **Calls:** `resolve, mkdir, _load_state`
- `RAGMaintenanceManager._load_state` (L41-L48): **Flow:** branching | **Calls:** `exists, loads, read_text`
- `RAGMaintenanceManager._save_state` (L50-L54): **Flow:** sequential | **Calls:** `write_text, dumps`
- `RAGMaintenanceManager._record_hash` (L57-L59): **Flow:** sequential | **Calls:** `dumps, hexdigest, sha256, encode`
- `RAGMaintenanceManager.ingest_and_deduplicate` (L61-L117): **Flow:** branching, context/I-O, iteration, error-handling | **Calls:** `resolve, mkdir, exists, sorted, _save_state, info` | Raises: `FileNotFoundError`
- `RAGMaintenanceManager.backup_index` (L119-L131): **Flow:** branching | **Calls:** `strftime, copytree, _save_state, info, exists, warning` | Raises: `FileNotFoundError`
- `RAGMaintenanceManager._resolve_script` (L133-L151): **Flow:** branching, iteration | **Calls:** `Path, join, FileNotFoundError, append, is_file, is_absolute` | Raises: `FileNotFoundError`
- `RAGMaintenanceManager._run_script` (L153-L169): **Flow:** branching | **Calls:** `_resolve_script, info, run, join, warning, strip`
- `RAGMaintenanceManager.rebuild_index` (L171-L179): **Flow:** branching | **Calls:** `_run_script, info`
- `RAGMaintenanceManager.evaluate` (L181-L193): **Flow:** sequential | **Calls:** `_run_script`
- `RAGMaintenanceManager.promote_or_rollback` (L195-L233): **Flow:** branching | **Calls:** `get, append, _save_state, Path, lower, isoformat`
- `parse_args` (L236-L288): **Flow:** sequential | **Calls:** `ArgumentParser, add_argument, parse_args, Path`
- `main` (L291-L314): **Flow:** branching | **Calls:** `parse_args, RAGMaintenanceManager, exists, rebuild_index, promote_or_rollback, ingest_and_deduplicate`

### `rag_prep/evaluate_no_rag.py`
- `load_test_data` (L19-L51): **Flow:** context/I-O, iteration, branching | **Calls:** `open, loads, next, append, strip`
- `evaluate` (L54-L154): **Flow:** iteration, context/I-O, error-handling, branching | **Calls:** `load_test_data, append, open, DictWriter, writeheader, writerows`

### `rag_prep/evaluate_rag.py`
- `load_test_data` (L12-L44): **Flow:** context/I-O, iteration, branching | **Calls:** `open, loads, next, append, strip`
- `evaluate_retrieval` (L47-L92): **Flow:** iteration | **Calls:** `load_test_data, retrieve_similar_emails, round`

### `rag_prep/evaluate_retrieval_rag.py`
- `load_test_data` (L11-L41): **Flow:** context/I-O, iteration, branching | **Calls:** `open, loads, next, append, strip`
- `evaluate_retrieval` (L44-L80): **Flow:** iteration, branching | **Calls:** `load_test_data, retrieve_similar_emails, round`

### `rag_prep/ingest_doc_rag.py`
- `load_training_data` (L21-L56): **Flow:** context/I-O, iteration, branching | **Calls:** `open, loads, next, append, strip`
- `ingest` (L63-L100): **Flow:** branching | **Calls:** `load_training_data, PersistentClient, get_or_create_collection, get, add, delete`

### `repair_orchestrator.py`
- `run_repair_cycle` (L11-L171): **Flow:** branching, error-handling, iteration | **Calls:** `deepcopy, get, PermissionError, modify_project_code, run_tests, append` | Raises: `PermissionError`

### `repo_map.py`
- `first_line_doc` (L7-L11): **Flow:** branching | **Calls:** `get_docstring, strip, splitlines`
- `infer_purpose_from_ast` (L14-L28): **Flow:** branching | **Calls:** `get_docstring, strip, join, splitlines`
- `extract_logic_summary` (L31-L76): **Flow:** iteration, branching | **Calls:** `walk, Module, fromkeys, append`
- `format_args` (L79-L91): **Flow:** branching | **Calls:** `extend, join, append`
- `extract_var_names` (L94-L101): **Flow:** iteration, branching | **Calls:** `append, extend, extract_var_names`
- `build_repo_map` (L104-L275): **Flow:** iteration, error-handling, branching | **Calls:** `resolve, sorted, extend, write_text, rglob, any`

### `retrieve_context_rag.py`
- `retrieve_similar_emails` (L8-L33): **Flow:** iteration | **Calls:** `PersistentClient, get_collection, query, append`

### `server_log_collector.py`
- `collect_project_logs_via_api` (L4-L17): **Flow:** iteration | **Calls:** `get_dependencies, get_logs, get_errors, _is_complete`
- `_is_complete` (L20-L26): **Flow:** branching, iteration | **Calls:** `get, values`
- `format_for_agent` (L29-L47): **Flow:** iteration, branching | **Calls:** `items, join, append, get`

### `test_adversarial_maintenance_workflow.py`
- `AdversarialWorkflowTests.setUp` (L13-L55): **Flow:** sequential | **Calls:** `TemporaryDirectory, mkdir, Path`
- `AdversarialWorkflowTests.tearDown` (L57-L58): **Flow:** sequential | **Calls:** `cleanup`
- `AdversarialWorkflowTests.run_workflow_with_mocks` (L60-L130): **Flow:** context/I-O | **Calls:** `object, process_maintenance_email, Path`
- `AdversarialWorkflowTests.test_01_rejected_plan_blocks_workspace` (L132-L157): **Flow:** sequential | **Calls:** `run_workflow_with_mocks, assert_not_called, assertEqual`
- `AdversarialWorkflowTests.test_02_denied_human_approval_blocks_workspace` (L159-L185): **Flow:** sequential | **Calls:** `run_workflow_with_mocks, assert_not_called, assertEqual`
- `AdversarialWorkflowTests.test_03_repair_limit_is_enforced` (L187-L242): **Flow:** context/I-O | **Calls:** `assertEqual, object, run_repair_cycle`
- `AdversarialWorkflowTests.test_04_repair_cycle_rejects_unapproved_plan` (L244-L256): **Flow:** context/I-O | **Calls:** `assertRaises, run_repair_cycle`
- `AdversarialWorkflowTests.test_05_repair_cycle_rejects_missing_implementation_permission` (L258-L275): **Flow:** context/I-O | **Calls:** `assertRaises, run_repair_cycle`

### `test_automated_test_runner.py`
- `create_test_file` (L9-L16): **Flow:** sequential | **Calls:** `write_text`
- `main` (L19-L111): **Flow:** context/I-O, error-handling | **Calls:** `TemporaryDirectory, Path, mkdir, create_test_file, run_tests, AssertionError` | Raises: `AssertionError`
- `_fake_process` (L114-L119): **Flow:** sequential | **Calls:** `MagicMock`
- `test_no_tests_collected_is_passing` (L122-L131): **Flow:** context/I-O | **Calls:** `patch, run_tests, _fake_process`
- `test_real_failure_still_fails` (L134-L143): **Flow:** context/I-O | **Calls:** `patch, run_tests, _fake_process`

### `test_code_modification_agent.py`
- `main` (L8-L114): **Flow:** context/I-O, error-handling | **Calls:** `TemporaryDirectory, mkdir, write_text, modify_project_code, read_text, Path` | Raises: `AssertionError`

### `test_code_modification_real.py`
- `main` (L11-L132): **Flow:** context/I-O, iteration | **Calls:** `TemporaryDirectory, Path, mkdir, write_text, copytree, modify_project_code`

### `test_code_modification_security.py`
- `test_approved_function_change_is_allowed` (L14-L33): **Flow:** sequential | **Calls:** `validate_function_changes`
- `test_module_constant_modification_is_blocked` (L40-L62): **Flow:** context/I-O | **Calls:** `raises, validate_function_changes`
- `test_unapproved_function_change_is_blocked` (L69-L93): **Flow:** context/I-O | **Calls:** `raises, validate_function_changes`
- `test_class_attribute_change_is_blocked` (L100-L124): **Flow:** context/I-O | **Calls:** `raises, validate_function_changes`
- `test_unapproved_class_method_change_is_blocked` (L131-L157): **Flow:** context/I-O | **Calls:** `raises, validate_function_changes`
- `test_function_signature_change_is_blocked` (L164-L182): **Flow:** context/I-O | **Calls:** `raises, validate_function_changes`
- `test_new_function_addition_is_blocked` (L189-L210): **Flow:** context/I-O | **Calls:** `raises, validate_function_changes`
- `test_ambiguous_function_name_is_blocked` (L217-L243): **Flow:** context/I-O | **Calls:** `raises, validate_function_changes`
- `test_qualified_function_name_is_allowed` (L250-L277): **Flow:** sequential | **Calls:** `validate_function_changes`
- `test_new_import_is_blocked` (L284-L303): **Flow:** context/I-O | **Calls:** `raises, validate_import_changes`
- `test_removing_existing_import_is_allowed` (L310-L328): **Flow:** sequential | **Calls:** `validate_import_changes`

### `test_codebase_intelligence_agent.py`
- `create_sample_project` (L9-L40): **Flow:** sequential | **Calls:** `write_text`
- `main` (L43-L101): **Flow:** context/I-O, iteration | **Calls:** `TemporaryDirectory, Path, create_sample_project, build_repo_map, investigate_codebase`

### `test_email_sender.py`
- `_pdf` (L12-L15): **Flow:** sequential | **Calls:** `write_bytes`
- `test_send_report_email_forwards_message` (L18-L46): **Flow:** sequential | **Calls:** `setattr, _pdf, send_report_email, append`
- `test_send_report_email_raises_when_transport_fails` (L49-L60): **Flow:** context/I-O | **Calls:** `setattr, raises, send_report_email, _pdf`

### `test_email_workflow_contract.py`
- `test_triage_strips_access_before_log_investigation` (L13-L45): **Flow:** context/I-O | **Calls:** `dumps, object, process_email, FakeAccess`
- `test_triage_still_passes_local_project_fields` (L48-L72): **Flow:** context/I-O | **Calls:** `object, process_email`

### `test_isolated_workspace_manager.py`
- `main` (L8-L102): **Flow:** context/I-O, error-handling | **Calls:** `TemporaryDirectory, Path, mkdir, write_text, create_isolated_workspace, exists` | Raises: `AssertionError`

### `test_local_project_access.py`
- `test_reads_file_when_under_limit` (L8-L12): **Flow:** sequential | **Calls:** `write_text, LocalProjectAccess, read_source_file`
- `test_rejects_file_over_limit` (L15-L22): **Flow:** context/I-O | **Calls:** `write_text, LocalProjectAccess, raises, read_source_file`
- `test_no_limit_reads_large_file` (L25-L29): **Flow:** sequential | **Calls:** `write_text, LocalProjectAccess, read_source_file`
- `test_rejects_path_escape` (L32-L36): **Flow:** context/I-O | **Calls:** `LocalProjectAccess, raises, read_source_file`

### `test_log_health_pdf.py`
- `_normalise` (L22-L24): **Flow:** sequential | **Calls:** `normalize_health_report`
- `test_agent_shape_maps_signals_and_action` (L27-L32): **Flow:** sequential | **Calls:** `_normalise`
- `test_placeholder_action_is_dropped` (L35-L46): **Flow:** sequential | **Calls:** `_normalise`
- `test_canonical_fields_still_work` (L49-L60): **Flow:** sequential | **Calls:** `_normalise`
- `test_summary_includes_top_action_for_warning` (L63-L67): **Flow:** sequential | **Calls:** `build_deterministic_summary, _normalise`
- `test_pdf_builds_with_findings` (L70-L78): **Flow:** sequential | **Calls:** `build_pdf_report, exists, _normalise, stat`

### `test_maintenance_workflow.py`
- `main` (L15-L91): **Flow:** iteration, branching | **Calls:** `process_maintenance_email, get`

### `test_production_api.py`
- `main` (L13-L24): **Flow:** iteration | **Calls:** `ProductionAPIClient, get_projects, health, whoami`

### `test_production_endpoints.py`
- `main` (L19-L40): **Flow:** branching | **Calls:** `ProductionAPIClient, pprint, get_projects, get_summary, get_files, get_logs`

### `test_project_matching_empty.py`
- `test_empty_registry_returns_no_match_without_calling_the_model` (L15-L20): **Flow:** context/I-O | **Calls:** `assert_not_called, patch, match_projects`
- `test_missing_registry_returns_no_match` (L23-L28): **Flow:** context/I-O | **Calls:** `assert_not_called, patch, match_projects`

### `test_provider_routing.py`
- `test_classify_email_routes_to_openai` (L10-L17): **Flow:** context/I-O | **Calls:** `assert_called_once, object, classify_email`
- `test_classify_email_routes_to_gemini_case_insensitively` (L20-L27): **Flow:** context/I-O | **Calls:** `assert_called_once, object, classify_email`
- `test_classify_email_defaults_to_openai` (L30-L34): **Flow:** context/I-O | **Calls:** `assert_called_once, object, classify_email`
- `test_classify_email_rejects_unknown_provider` (L37-L42): **Flow:** error-handling | **Calls:** `classify_email`
- `test_triage_threads_provider_to_classification_and_drafting` (L45-L62): **Flow:** context/I-O | **Calls:** `object, process_email`
- `test_maintenance_threads_provider_to_classification` (L65-L84): **Flow:** context/I-O | **Calls:** `object, process_maintenance_email`

### `test_rag_maintenance_paths.py`
- `test_resolves_scripts_from_rag_prep` (L8-L15): **Flow:** sequential | **Calls:** `mkdir, write_text, RAGMaintenanceManager, _resolve_script, resolve`
- `test_prefers_root_script` (L18-L26): **Flow:** sequential | **Calls:** `mkdir, write_text, RAGMaintenanceManager, _resolve_script, resolve`
- `test_missing_script_reports_both_locations` (L29-L35): **Flow:** context/I-O | **Calls:** `RAGMaintenanceManager, raises, _resolve_script`
- `test_scripts_dir_can_be_disabled` (L38-L45): **Flow:** context/I-O | **Calls:** `mkdir, write_text, RAGMaintenanceManager, raises, _resolve_script`

### `test_remote_investigation_flow.py`
- `_fake_api` (L9-L24): **Flow:** sequential | **Calls:** `MagicMock`
- `test_remote_read_repository_map_uses_api` (L27-L31): **Flow:** sequential | **Calls:** `RemoteProjectAccess, read_repository_map, _fake_api`
- `test_remote_repository_map_prefers_the_project_map` (L34-L52): **Flow:** sequential | **Calls:** `_fake_api, RemoteProjectAccess, read_repository_map, startswith, assert_called_once_with, assert_not_called`
- `test_remote_repository_map_match_is_case_insensitive` (L55-L64): **Flow:** sequential | **Calls:** `_fake_api, RemoteProjectAccess, assert_called_once_with, read_repository_map`
- `test_remote_repository_map_is_marked_generated_when_missing` (L67-L76): **Flow:** sequential | **Calls:** `_fake_api, RemoteProjectAccess, read_repository_map, assert_not_called`
- `test_remote_repository_map_falls_back_when_fetch_fails` (L79-L93): **Flow:** sequential | **Calls:** `_fake_api, ProductionAPIError, RemoteProjectAccess, read_repository_map`
- `test_remote_read_source_file_enforces_size_limit` (L96-L104): **Flow:** error-handling | **Calls:** `_fake_api, RemoteProjectAccess, read_source_file`
- `test_remote_read_source_file_rejects_non_python` (L107-L113): **Flow:** error-handling | **Calls:** `RemoteProjectAccess, _fake_api, read_source_file`
- `test_investigate_codebase_accepts_remote_project` (L117-L150): **Flow:** sequential | **Calls:** `_fake_api, RemoteProjectAccess, MagicMock, investigate_codebase`

### `test_repair_orchestrator.py`
- `main` (L12-L131): **Flow:** context/I-O, iteration | **Calls:** `TemporaryDirectory, Path, mkdir, write_text, copytree, run_repair_cycle`

### `test_repo_map_and_config.py`
- `_read_map` (L11-L12): **Flow:** sequential | **Calls:** `read_text`
- `test_skips_excluded_directories_inside_the_root` (L15-L24): **Flow:** sequential | **Calls:** `mkdir, write_text, build_repo_map, _read_map`
- `test_indexes_a_root_that_sits_under_an_excluded_directory` (L27-L34): **Flow:** sequential | **Calls:** `mkdir, write_text, build_repo_map, _read_map`
- `test_example_reporter_config_is_valid_and_sanitised` (L37-L46): **Flow:** iteration | **Calls:** `loads, read_text, endswith`
- `test_helpme_points_at_the_generated_map` (L49-L54): **Flow:** sequential | **Calls:** `read_text, splitlines`

### `test_requirements.py`
- `_canon` (L39-L40): **Flow:** sequential | **Calls:** `lower, sub`
- `_entries` (L43-L51): **Flow:** iteration, branching | **Calls:** `splitlines, strip, match, read_text, startswith, split`
- `test_runtime_requirements_cover_the_direct_imports_and_are_bounded` (L54-L59): **Flow:** iteration | **Calls:** `items, _entries`
- `test_dev_requirements_extend_the_runtime_set` (L62-L67): **Flow:** sequential | **Calls:** `read_text, _entries`
- `test_lockfile_pins_every_direct_dependency_with_an_exact_version` (L70-L76): **Flow:** iteration | **Calls:** `items, _entries, fullmatch`
- `test_lockfile_excludes_retired_heavy_packages` (L79-L83): **Flow:** iteration | **Calls:** `_canon, read_text`
- `test_lockfile_and_runtime_files_do_not_reference_live_secrets` (L86-L90): **Flow:** iteration | **Calls:** `read_text`

### `test_workflow_result_formatting.py`
- `test_maintenance_category_uses_email_category` (L39-L42): **Flow:** sequential | **Calls:** `format_workflow_category`
- `test_matched_projects_render_as_names` (L45-L48): **Flow:** sequential | **Calls:** `format_matched_projects`
- `test_maintenance_draft_is_parsed_per_project` (L51-L57): **Flow:** sequential | **Calls:** `format_workflow_draft`
- `test_triage_draft_is_unchanged` (L60-L63): **Flow:** sequential | **Calls:** `format_workflow_draft`
- `test_multiple_project_drafts_are_all_shown` (L66-L78): **Flow:** sequential | **Calls:** `format_workflow_draft`
- `test_no_match_shows_the_reason_instead_of_raw_json` (L81-L89): **Flow:** sequential | **Calls:** `format_workflow_draft`
- `test_unknown_shape_falls_back_to_json` (L92-L95): **Flow:** sequential | **Calls:** `format_workflow_draft`
- `test_format_draft_handles_strings_and_empty_values` (L98-L101): **Flow:** sequential | **Calls:** `format_draft`

### `workflow_studio.py`
- `ApprovalDialog.__init__` (L251-L289): **Flow:** sequential | **Calls:** `__init__, setWindowTitle, resize, QVBoxLayout, QLabel, addWidget`
- `EmailFetchWorker.__init__` (L296-L299): **Flow:** sequential | **Calls:** `__init__, super`
- `EmailFetchWorker.run` (L301-L306): **Flow:** error-handling | **Calls:** `fetch_recent_emails, emit, format_exc`
- `LogHealthWorker.__init__` (L313-L326): **Flow:** sequential | **Calls:** `__init__, super`
- `LogHealthWorker.run` (L328-L374): **Flow:** error-handling, branching, iteration | **Calls:** `check_all_projects_health, emit, items, ProductionAPIClient, get, format_exc`
- `ApiTestWorker.__init__` (L381-L384): **Flow:** sequential | **Calls:** `__init__, super`
- `ApiTestWorker.run` (L386-L411): **Flow:** error-handling, context/I-O | **Calls:** `emit, ProductionAPIClient, health, whoami, get_projects, sum`
- `ApiProjectsWorker.__init__` (L418-L421): **Flow:** sequential | **Calls:** `__init__, super`
- `ApiProjectsWorker.run` (L423-L435): **Flow:** error-handling, context/I-O | **Calls:** `emit, ProductionAPIClient, load_workflow_projects, items, format_exc`
- `WorkflowWorker.__init__` (L443-L464): **Flow:** sequential | **Calls:** `__init__, Event, super`
- `WorkflowWorker.set_approval_decision` (L466-L468): **Flow:** sequential | **Calls:** `none`
- `WorkflowWorker._approval_callback` (L470-L481): **Flow:** sequential | **Calls:** `clear, emit, wait`
- `WorkflowWorker._build_api_client` (L483-L491): **Flow:** branching, error-handling | **Calls:** `ProductionAPIClient`
- `WorkflowWorker.run` (L493-L525): **Flow:** error-handling, branching | **Calls:** `_build_api_client, emit, process_email, process_maintenance_email, format_exc, close`
- `WorkflowStudio.__init__` (L529-L547): **Flow:** sequential | **Calls:** `__init__, setWindowTitle, resize, _build_ui, _load_config, super`
- `WorkflowStudio._build_ui` (L549-L780): **Flow:** sequential | **Calls:** `QWidget, setCentralWidget, QVBoxLayout, setContentsMargins, setSpacing, QHBoxLayout`
- `WorkflowStudio._set_status` (L782-L786): **Flow:** sequential | **Calls:** `setText, setObjectName, unpolish, polish, style`
- `WorkflowStudio._browse_workspace` (L788-L795): **Flow:** branching | **Calls:** `getExistingDirectory, text, setText`
- `WorkflowStudio._load_config` (L797-L824): **Flow:** branching, error-handling | **Calls:** `copy, exists, setCurrentText, setText, setPlainText, _apply_env_vars`
- `WorkflowStudio._apply_env_vars` (L826-L834): **Flow:** branching | **Calls:** `strip, text`
- `WorkflowStudio._save_config` (L836-L859): **Flow:** error-handling | **Calls:** `write_text, _apply_env_vars, _set_status, loads, currentText, strip`
- `WorkflowStudio._fetch_emails` (L863-L880): **Flow:** sequential | **Calls:** `setEnabled, _set_status, QThread, EmailFetchWorker, moveToThread, connect`
- `WorkflowStudio._on_emails_fetched` (L882-L902): **Flow:** branching, iteration | **Calls:** `setEnabled, blockSignals, clear, _set_status, _load_email_into_editor, addItem`
- `WorkflowStudio._on_email_selected` (L904-L907): **Flow:** branching | **Calls:** `itemData, _load_email_into_editor`
- `WorkflowStudio._load_email_into_editor` (L909-L911): **Flow:** sequential | **Calls:** `setPlainText, format_email_for_editor`
- `WorkflowStudio._on_email_fetch_failed` (L913-L922): **Flow:** sequential | **Calls:** `setEnabled, _set_status, setPlainText, warning`
- `WorkflowStudio._test_api_connection` (L926-L951): **Flow:** branching | **Calls:** `strip, setEnabled, _set_status, QThread, ApiTestWorker, moveToThread`
- `WorkflowStudio._on_api_test_finished` (L953-L975): **Flow:** sequential | **Calls:** `setEnabled, _set_status, setPlainText, information, dumps, get`
- `WorkflowStudio._on_api_test_failed` (L977-L985): **Flow:** sequential | **Calls:** `setEnabled, _set_status, setPlainText, critical`
- `WorkflowStudio._load_projects_from_api` (L987-L1012): **Flow:** branching | **Calls:** `strip, setEnabled, _set_status, QThread, ApiProjectsWorker, moveToThread`
- `WorkflowStudio._on_api_projects_loaded` (L1014-L1047): **Flow:** branching, error-handling, iteration | **Calls:** `setEnabled, _set_status, items, setPlainText, information, warning`
- `WorkflowStudio._on_api_projects_failed` (L1049-L1057): **Flow:** sequential | **Calls:** `setEnabled, _set_status, setPlainText, critical`
- `WorkflowStudio._check_log_health` (L1061-L1088): **Flow:** branching | **Calls:** `loads, setEnabled, _set_status, QThread, LogHealthWorker, moveToThread`
- `WorkflowStudio._on_log_health_finished` (L1090-L1097): **Flow:** sequential | **Calls:** `setEnabled, _set_status, setPlainText, setCurrentWidget, format_health_report_text, dumps`
- `WorkflowStudio._on_log_health_failed` (L1099-L1107): **Flow:** sequential | **Calls:** `setEnabled, _set_status, setPlainText, critical`
- `WorkflowStudio._run_workflow` (L1111-L1152): **Flow:** branching | **Calls:** `strip, loads, currentData, setEnabled, _set_status, QThread`
- `WorkflowStudio._handle_approval_prompt` (L1154-L1160): **Flow:** branching | **Calls:** `ApprovalDialog, exec, set_approval_decision`
- `WorkflowStudio._on_workflow_finished` (L1162-L1184): **Flow:** branching | **Calls:** `setEnabled, lower, setPlainText, format_workflow_category, format_matched_projects, setText`
- `WorkflowStudio._on_workflow_failed` (L1186-L1195): **Flow:** sequential | **Calls:** `setEnabled, _set_status, setPlainText, critical`
- `WorkflowStudio._copy_response` (L1197-L1199): **Flow:** sequential | **Calls:** `setText, _set_status, toPlainText, clipboard`
- `format_workflow_category` (L65-L72): **Flow:** sequential | **Calls:** `get`
- `format_matched_projects` (L75-L92): **Flow:** branching | **Calls:** `get, join`
- `format_draft` (L95-L109): **Flow:** branching | **Calls:** `get, dumps`
- `format_workflow_draft` (L112-L139): **Flow:** branching, iteration | **Calls:** `get, dumps, append, format_draft, join, lower`
- `main` (L1202-L1208): **Flow:** sequential | **Calls:** `QApplication, setFont, setStyleSheet, WorkflowStudio, show, exit`
