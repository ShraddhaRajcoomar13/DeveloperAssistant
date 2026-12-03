# Repository Discovery Map

> **Agent Instructions:** Read **Section 1 (Module Directory)** first to locate the relevant file by purpose. Consult **Section 2 (Symbol Index)** to identify class/function names and line ranges before inspecting **Section 3 (Logic & Call Graph)** or opening source files.

---

## 1. Module Directory (Purpose First)

| Module | Primary Purpose | Classes | Functions | Config/Vars |
| :--- | :--- | :---: | :---: | :---: |
| `automated_test_runner.py` | Provides function(s): run_tests. | 0 | 1 | 2 |
| `code_modification_agent.py` | Provides function(s): calculate_sha256, resolve_workspace_file, read_affected_files, extract_functions. | 0 | 13 | 4 |
| `codebase_intelligence_agent.py` | Provides function(s): read_repository_map, read_source_file, investigate_codebase. | 0 | 3 | 4 |
| `data_prep/check_splits.py` | Provides function(s): load_records. | 0 | 1 | 3 |
| `data_prep/inspect_dataset.py` | Provides function(s): inspect_dataset. | 0 | 1 | 1 |
| `depreciated_fine_tuning/baseline.py` | Configuration / script module (baseline). | 0 | 0 | 2 |
| `depreciated_fine_tuning/check_access.py` | Configuration / script module (check_access). | 0 | 0 | 2 |
| `depreciated_fine_tuning/fine_tune.py` | Configuration / script module (fine_tune). | 0 | 0 | 2 |
| `depreciated_fine_tuning/upload_training_files.py` | Configuration / script module (upload_training_files). | 0 | 0 | 3 |
| `email_agent_action.py` | SyntaxError on line 1: invalid syntax | 0 | 0 | 0 |
| `email_classifier_rag.py` | Provides function(s): build_prompt, validate_result, classify_with_openai, classify_with_gemini. | 0 | 4 | 4 |
| `email_reader.py` | Provides function(s): fetch_recent_emails, format_email_for_editor. | 0 | 2 | 0 |
| `email_response_agent.py` | Provides function(s): build_response_prompt, draft_with_openai, draft_with_gemini, draft_email_response. | 0 | 4 | 3 |
| `email_workflow.py` | Provides function(s): process_email. | 0 | 1 | 0 |
| `isolated_workspace_manager.py` | Provides function(s): is_within_directory, is_sensitive_file, calculate_sha256, create_isolated_workspace. | 0 | 4 | 5 |
| `log_health_agent.py` | Provides function(s): collect_project_logs, _assess_single_project_openai, _assess_single_project_gemini, check_all_projects_health. | 0 | 5 | 4 |
| `log_investigation_agent.py` | Provides function(s): investigate_issue. | 0 | 1 | 2 |
| `maintenance_planning_agent.py` | Provides function(s): create_maintenance_plan. | 0 | 1 | 2 |
| `maintenance_reporting_agent.py` | Provides function(s): create_maintenance_report. | 0 | 1 | 2 |
| `maintenance_workflow.py` | Provides function(s): normalize_evaluation, normalize_maintenance_plan, request_human_approval, process_maintenance_email. | 0 | 4 | 0 |
| `not_used_local_LLM/test_torch.py` | Configuration / script module (test_torch). | 0 | 0 | 3 |
| `plan_evaluation_agent.py` | Provides function(s): evaluate_maintenance_plan. | 0 | 1 | 2 |
| `project_matching_agent.py` | Provides function(s): match_projects. | 0 | 1 | 2 |
| `rag_maintenance.py` | Defines RAGMaintenanceManager and 2 function(s). | 1 | 2 | 1 |
| `rag_prep/compare_providers_rag.py` | Configuration / script module (compare_providers_rag). | 0 | 0 | 5 |
| `rag_prep/evaluate_no_rag.py` | Provides function(s): load_test_data, evaluate. | 0 | 2 | 2 |
| `rag_prep/evaluate_rag.py` | Provides function(s): load_test_data, evaluate_retrieval. | 0 | 2 | 2 |
| `rag_prep/evaluate_retrieval_rag.py` | Provides function(s): load_test_data, evaluate_retrieval. | 0 | 2 | 1 |
| `rag_prep/ingest_doc_rag.py` | Provides function(s): load_training_data, ingest. | 0 | 2 | 3 |
| `repair_orchestrator.py` | Provides function(s): run_repair_cycle. | 0 | 1 | 1 |
| `repo_map.py` | Provides function(s): first_line_doc, infer_purpose_from_ast, extract_logic_summary, format_args. | 0 | 6 | 1 |
| `retrieve_context_rag.py` | Provides function(s): retrieve_similar_emails. | 0 | 1 | 2 |
| `test_adversarial_maintenance_workflow.py` | Defines class(es): AdversarialWorkflowTests. | 1 | 0 | 0 |
| `test_automated_test_runner.py` | Provides function(s): create_test_file, main. | 0 | 2 | 0 |
| `test_code_modification_agent.py` | Provides function(s): main. | 0 | 1 | 0 |
| `test_code_modification_real.py` | Provides function(s): main. | 0 | 1 | 0 |
| `test_code_modification_security.py` | Provides function(s): test_approved_function_change_is_allowed, test_module_constant_modification_is_blocked, test_unapproved_function_change_is_blocked, test_class_attribute_change_is_blocked. | 0 | 11 | 0 |
| `test_codebase_intelligence_agent.py` | Provides function(s): create_sample_project, main. | 0 | 2 | 0 |
| `test_email_response_agent.py` | Configuration / script module (test_email_response_agent). | 0 | 0 | 3 |
| `test_email_workflow.py` | Configuration / script module (test_email_workflow). | 0 | 0 | 5 |
| `test_isolated_workspace_manager.py` | Provides function(s): main. | 0 | 1 | 0 |
| `test_log_investigation_agent.py` | Configuration / script module (test_log_investigation_agent). | 0 | 0 | 5 |
| `test_maintenance_planning_agent.py` | Configuration / script module (test_maintenance_planning_agent). | 0 | 0 | 6 |
| `test_maintenance_reporting_agent.py` | Configuration / script module (test_maintenance_reporting_agent). | 0 | 0 | 11 |
| `test_maintenance_workflow.py` | Configuration / script module (test_maintenance_workflow). | 0 | 0 | 5 |
| `test_maintenance_workflow_code_defect.py` | Configuration / script module (test_maintenance_workflow_code_defect). | 0 | 0 | 12 |
| `test_plan_evaluation_agent.py` | Configuration / script module (test_plan_evaluation_agent). | 0 | 0 | 8 |
| `test_project_matching_agent.py` | Configuration / script module (test_project_matching_agent). | 0 | 0 | 2 |
| `test_repair_orchestrator.py` | Provides function(s): main. | 0 | 1 | 0 |
| `workflow_studio.py` | Defines ApprovalDialog, EmailFetchWorker, LogHealthWorker and 1 function(s). | 5 | 1 | 4 |

---

## 2. Symbol Index (Names, Signatures & Locations)

### `automated_test_runner.py`
*Provides function(s): run_tests.*

- **VAR** `MAX_REPAIR_ATTEMPTS` (L8): `3`
- **VAR** `DEFAULT_TIMEOUT` (L9): `300`
- **FUNC** `run_tests(workspace_path, attempt, timeout_seconds)` (L12-L103) — No description provided.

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

- **VAR** `OPENAI_MODEL` (L11): `os.getenv('OPENAI_MODEL', 'gpt-4.1-mini-2025-04-14`
- **VAR** `MAX_DISCOVERY_STEPS` (L16): `8`
- **VAR** `MAX_SOURCE_CHARS` (L17): `12000`
- **VAR** `SYSTEM_INSTRUCTIONS` (L20): `'\nYou are a Codebase Intelligence Agent.\n\nYour `
- **FUNC** `read_repository_map(project_path)` (L61-L76) — Read the existing REPO_MAP.md.
- **FUNC** `read_source_file(project_path, relative_path)` (L79-L103) — Read an individual source file discovered through the map.
- **FUNC** `investigate_codebase(email, category, project, logs, max_steps)` (L106-L267) — Investigate an issue using recursive repository discovery.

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

### `email_reader.py`
*Provides function(s): fetch_recent_emails, format_email_for_editor.*

- **FUNC** `fetch_recent_emails(days, max_items)` (L5-L20) — Replace the body below with your existing pywin32 / Outlook / Graph reader.
- **FUNC** `format_email_for_editor(msg)` (L23-L33) — No description provided.

### `email_response_agent.py`
*Provides function(s): build_response_prompt, draft_with_openai, draft_with_gemini, draft_email_response.*

- **VAR** `OPENAI_MODEL` (L17): `os.getenv('OPENAI_MODEL', 'gpt-4.1-mini-2025-04-14`
- **VAR** `GEMINI_MODEL` (L22): `os.getenv('GEMINI_MODEL', 'gemini-3.8-flash')`
- **VAR** `SYSTEM_INSTRUCTIONS` (L32): `"\nYou are a professional business email response `
- **FUNC** `build_response_prompt(email, category, investigation, fix_status)` (L55-L80) — No description provided.
- **FUNC** `draft_with_openai(prompt)` (L87-L121) — No description provided.
- **FUNC** `draft_with_gemini(prompt)` (L128-L158) — No description provided.
- **FUNC** `draft_email_response(email, category, investigation, fix_status, provider)` (L165-L198) — No description provided.

### `email_workflow.py`
*Provides function(s): process_email.*

- **FUNC** `process_email(email, projects, logs_by_project)` (L9-L99) — Coordinates the email classification,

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

- **FUNC** `normalize_evaluation(evaluation)` (L21-L63) — Standardise the independent plan evaluation.
- **FUNC** `normalize_maintenance_plan(plan_response)` (L66-L91) — Extract and validate the actual maintenance plan.
- **FUNC** `request_human_approval(project_name, maintenance_plan, plan_evaluation, approval_callback)` (L94-L187) — Request explicit human approval before implementation.
- **FUNC** `process_maintenance_email(email, projects, logs_by_project, workspace_root, provider, approval_callback)` (L190-L628) — Complete maintenance workflow.

### `not_used_local_LLM/test_torch.py`
*Configuration / script module (test_torch).*

- **VAR** `a` (L5): `torch.tensor([[1.0, 2.0], [3.0, 4.0]])`
- **VAR** `b` (L6): `torch.tensor([[5.0, 6.0], [7.0, 8.0]])`
- **VAR** `result` (L9): `torch.matmul(a, b)`

### `plan_evaluation_agent.py`
*Provides function(s): evaluate_maintenance_plan.*

- **VAR** `OPENAI_MODEL` (L10): `os.getenv('OPENAI_MODEL', 'gpt-4.1-mini-2025-04-14`
- **VAR** `SYSTEM_INSTRUCTIONS` (L15): `'\nYou are an independent Software Maintenance Pla`
- **FUNC** `evaluate_maintenance_plan(email, category, project, investigation, maintenance_plan)` (L55-L161) — No description provided.

### `project_matching_agent.py`
*Provides function(s): match_projects.*

- **VAR** `OPENAI_MODEL` (L10): `os.getenv('OPENAI_MODEL', 'gpt-4.1-mini-2025-04-14`
- **VAR** `SYSTEM_INSTRUCTIONS` (L16): `'\nYou are a project matching agent.\n\nYour task `
- **FUNC** `match_projects(email, projects)` (L33-L111) — No description provided.

### `rag_maintenance.py`
*Defines RAGMaintenanceManager and 2 function(s).*

- **VAR** `logger` (L19): `logging.getLogger(__name__)`
- **CLASS** `RAGMaintenanceManager` (L22-L211) — No description provided.
  - Method `__init__(self, base_dir, chroma_dir, backup_root, state_file)` (L23-L35) — No description provided.
  - Method `_load_state(self)` (L37-L44) — No description provided.
  - Method `_save_state(self)` (L46-L50) — No description provided.
  - Method `_record_hash(record)` (L53-L55) — No description provided.
  - Method `ingest_and_deduplicate(self, new_records_path, target_jsonl_path)` (L57-L113) — Deduplicate approved records by content hash and append to target JSONL.
  - Method `backup_index(self)` (L115-L127) — Create a timestamped snapshot of the current ChromaDB directory.
  - Method `_run_script(self, script_name, extra_args)` (L129-L147) — No description provided.
  - Method `rebuild_index(self, ingest_script, collection)` (L149-L157) — Run the ingestion script to rebuild or update the vector index.
  - Method `evaluate(self, retrieval_script, rag_eval_script, baseline_script)` (L159-L171) — Run retrieval, RAG classification, and baseline evaluation scripts.
  - Method `promote_or_rollback(self, promote, eval_outputs, notes)` (L173-L211) — Promote the updated index or roll back to the latest backup.
- **FUNC** `parse_args()` (L214-L257) — No description provided.
- **FUNC** `main()` (L260-L283) — No description provided.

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
- **FUNC** `build_repo_map(root, output_file)` (L104-L271) — No description provided.

### `retrieve_context_rag.py`
*Provides function(s): retrieve_similar_emails.*

- **VAR** `DB_DIRECTORY` (L4): `'embeddings/chroma_db'`
- **VAR** `COLLECTION_NAME` (L5): `'email_classification'`
- **FUNC** `retrieve_similar_emails(email, top_k)` (L8-L33) — No description provided.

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
*Provides function(s): create_test_file, main.*

- **FUNC** `create_test_file(workspace, content)` (L8-L15) — No description provided.
- **FUNC** `main()` (L18-L110) — No description provided.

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

### `test_email_workflow.py`
*Configuration / script module (test_email_workflow).*

- **VAR** `projects` (L9): `{'Supplier_ETL': {'location': 'C:\\Projects\\Suppl`
- **VAR** `email` (L37): `'\nSubject: Supplier ETL Job Failed\n\nThe supplie`
- **VAR** `logs_by_project` (L51): `{'Supplier_ETL': ['2026-12-03 05:00:01 INFO Starti`
- **VAR** `result` (L67): `process_email(email=email, projects=projects, logs`
- **VAR** `draft` (L95): `result.get('email_response', {})`

### `test_isolated_workspace_manager.py`
*Provides function(s): main.*

- **FUNC** `main()` (L8-L102) — No description provided.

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
*Configuration / script module (test_maintenance_workflow).*

- **VAR** `email` (L5): `'\nSubject: Supplier ETL job failure\n\nThe suppli`
- **VAR** `projects` (L14): `{'Supplier_ETL': {'location': 'C:\\Users\\Shraddha`
- **VAR** `logs_by_project` (L24): `{'Supplier_ETL': '\n    2026-12-03 08:00:00 INFO S`
- **VAR** `workspace_root` (L34): `'C:\\Users\\Shraddha\\Downloads\\BusinessMicroserv`
- **VAR** `result` (L41): `process_maintenance_email(approval_callback=lambda`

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

### `test_project_matching_agent.py`
*Configuration / script module (test_project_matching_agent).*

- **VAR** `projects` (L5): `{'Supplier_ETL': {'location': 'C:/Projects/Supplie`
- **VAR** `test_emails` (L21): `[{'name': 'Single project match', 'email': '\n    `

### `test_repair_orchestrator.py`
*Provides function(s): main.*

- **FUNC** `main()` (L12-L131) — No description provided.

### `workflow_studio.py`
*Defines ApprovalDialog, EmailFetchWorker, LogHealthWorker and 1 function(s).*

- **VAR** `CONFIG_PATH` (L37): `Path('workflow_ui_config.json')`
- **VAR** `DEFAULT_CONFIG` (L39): `{'provider': 'openai', 'openai_model': os.getenv('`
- **VAR** `SAMPLE_EMAIL` (L58): `"Subject: Supplier ETL Job Failed\n\nGood morning,`
- **VAR** `STYLESHEET` (L67): `'\nQMainWindow, QWidget {\n    background-color: #`
- **CLASS** `ApprovalDialog(QDialog)` (L174-L215) — Modal human-in-the-loop gate for maintenance_workflow.py.
  - Method `__init__(self, project_name, plan, evaluation, parent)` (L177-L215) — No description provided.
- **CLASS** `EmailFetchWorker(QObject)` (L218-L232) — No description provided.
  - Attributes: `fetched, failed`
  - Method `__init__(self, days, max_items)` (L222-L225) — No description provided.
  - Method `run(self)` (L227-L232) — No description provided.
- **CLASS** `LogHealthWorker(QObject)` (L235-L254) — No description provided.
  - Attributes: `finished, failed`
  - Method `__init__(self, projects, logs_by_project, provider)` (L239-L243) — No description provided.
  - Method `run(self)` (L245-L254) — No description provided.
- **CLASS** `WorkflowWorker(QObject)` (L257-L310) — No description provided.
  - Attributes: `finished, failed, approval_requested`
  - Method `__init__(self, mode, email, projects, logs_by_project, workspace_root, provider)` (L262-L279) — No description provided.
  - Method `set_approval_decision(self, approved)` (L281-L283) — No description provided.
  - Method `_approval_callback(self, project_name, maintenance_plan, plan_evaluation)` (L285-L289) — No description provided.
  - Method `run(self)` (L291-L310) — No description provided.
- **CLASS** `WorkflowStudio(QMainWindow)` (L313-L729) — No description provided.
  - Method `__init__(self)` (L314-L328) — No description provided.
  - Method `_build_ui(self)` (L330-L500) — No description provided.
  - Method `_set_status(self, text, badge_name)` (L502-L506) — No description provided.
  - Method `_browse_workspace(self)` (L508-L511) — No description provided.
  - Method `_load_config(self)` (L513-L527) — No description provided.
  - Method `_apply_env_vars(self)` (L529-L533) — No description provided.
  - Method `_save_config(self)` (L535-L554) — No description provided.
  - Method `_fetch_emails(self)` (L556-L571) — No description provided.
  - Method `_on_emails_fetched(self, emails)` (L573-L593) — No description provided.
  - Method `_on_email_selected(self, combo_index)` (L595-L598) — No description provided.
  - Method `_load_email_into_editor(self, msg_idx)` (L600-L602) — No description provided.
  - Method `_on_email_fetch_failed(self, error_trace)` (L604-L612) — No description provided.
  - Method `_check_log_health(self)` (L614-L639) — No description provided.
  - Method `_on_log_health_finished(self, report)` (L641-L646) — No description provided.
  - Method `_on_log_health_failed(self, error_trace)` (L648-L652) — No description provided.
  - Method `_run_workflow(self)` (L654-L689) — No description provided.
  - Method `_handle_approval_prompt(self, project_name, plan, evaluation)` (L691-L695) — No description provided.
  - Method `_on_workflow_finished(self, result)` (L697-L719) — No description provided.
  - Method `_on_workflow_failed(self, error_trace)` (L721-L725) — No description provided.
  - Method `_copy_response(self)` (L727-L729) — No description provided.
- **FUNC** `main()` (L732-L738) — No description provided.

---

## 3. Logic & Execution Breakdown (Inspect After Selecting Target)

### `automated_test_runner.py`
- `run_tests` (L12-L103): **Flow:** branching, error-handling | **Calls:** `resolve, FileNotFoundError, ValueError, run, Path, exists` | Raises: `FileNotFoundError, ValueError`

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
- `read_repository_map` (L61-L76): **Flow:** branching | **Calls:** `read_text, Path, exists, FileNotFoundError` | Raises: `FileNotFoundError`
- `read_source_file` (L79-L103): **Flow:** branching | **Calls:** `resolve, read_text, is_relative_to, ValueError, is_file, FileNotFoundError` | Raises: `ValueError, FileNotFoundError`
- `investigate_codebase` (L106-L267): **Flow:** iteration, branching, error-handling | **Calls:** `read_repository_map, OpenAI, create, get, loads, append`

### `data_prep/check_splits.py`
- `load_records` (L12-L20): **Flow:** context/I-O, iteration, branching | **Calls:** `open, strip, append, loads`

### `data_prep/inspect_dataset.py`
- `inspect_dataset` (L9-L94): **Flow:** branching, context/I-O, iteration, error-handling | **Calls:** `defaultdict, Counter, most_common, exists, FileNotFoundError, open` | Raises: `FileNotFoundError, ValueError`

### `email_classifier_rag.py`
- `build_prompt` (L67-L98): **Flow:** iteration, branching | **Calls:** `join, append, dumps`
- `validate_result` (L105-L116): **Flow:** branching | **Calls:** `loads, get, ValueError` | Raises: `ValueError`
- `classify_with_openai` (L123-L170): **Flow:** branching | **Calls:** `OpenAI, build_prompt, perf_counter, create, validate_result, round`
- `classify_with_gemini` (L177-L226): **Flow:** branching | **Calls:** `Client, build_prompt, perf_counter, generate_content, validate_result, round`

### `email_reader.py`
- `fetch_recent_emails` (L5-L20): **Flow:** sequential | **Calls:** `NotImplementedError` | Raises: `NotImplementedError`
- `format_email_for_editor` (L23-L33): **Flow:** branching | **Calls:** `get, append, join, strip`

### `email_response_agent.py`
- `build_response_prompt` (L55-L80): **Flow:** sequential | **Calls:** `dumps`
- `draft_with_openai` (L87-L121): **Flow:** sequential | **Calls:** `OpenAI, create, loads`
- `draft_with_gemini` (L128-L158): **Flow:** sequential | **Calls:** `Client, generate_content, loads, getenv, GenerateContentConfig`
- `draft_email_response` (L165-L198): **Flow:** branching | **Calls:** `build_response_prompt, lower, draft_with_openai, draft_with_gemini, ValueError` | Raises: `ValueError`

### `email_workflow.py`
- `process_email` (L9-L99): **Flow:** branching, iteration | **Calls:** `retrieve_similar_emails, classify_with_openai, match_projects, join, draft_email_response, get`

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

### `log_investigation_agent.py`
- `investigate_issue` (L44-L132): **Flow:** sequential | **Calls:** `OpenAI, create, loads, dumps`

### `maintenance_planning_agent.py`
- `create_maintenance_plan` (L39-L189): **Flow:** sequential | **Calls:** `OpenAI, create, loads, get, dumps`

### `maintenance_reporting_agent.py`
- `create_maintenance_report` (L47-L218): **Flow:** sequential | **Calls:** `OpenAI, create, loads, get, dumps`

### `maintenance_workflow.py`
- `normalize_evaluation` (L21-L63): **Flow:** branching, iteration | **Calls:** `upper, get, setdefault`
- `normalize_maintenance_plan` (L66-L91): **Flow:** branching, iteration | **Calls:** `ValueError, get` | Raises: `ValueError`
- `request_human_approval` (L94-L187): **Flow:** iteration, error-handling, branching | **Calls:** `get, approval_callback, lower, strip, input`
- `process_maintenance_email` (L190-L628): **Flow:** branching, iteration, error-handling | **Calls:** `retrieve_similar_emails, classify_with_openai, match_projects, get, resolve, append`

### `plan_evaluation_agent.py`
- `evaluate_maintenance_plan` (L55-L161): **Flow:** sequential | **Calls:** `OpenAI, create, loads, get, dumps`

### `project_matching_agent.py`
- `match_projects` (L33-L111): **Flow:** branching | **Calls:** `OpenAI, create, loads, ValueError, get, items` | Raises: `ValueError`

### `rag_maintenance.py`
- `RAGMaintenanceManager.__init__` (L23-L35): **Flow:** sequential | **Calls:** `resolve, mkdir, _load_state`
- `RAGMaintenanceManager._load_state` (L37-L44): **Flow:** branching | **Calls:** `exists, loads, read_text`
- `RAGMaintenanceManager._save_state` (L46-L50): **Flow:** sequential | **Calls:** `write_text, dumps`
- `RAGMaintenanceManager._record_hash` (L53-L55): **Flow:** sequential | **Calls:** `dumps, hexdigest, sha256, encode`
- `RAGMaintenanceManager.ingest_and_deduplicate` (L57-L113): **Flow:** branching, context/I-O, iteration, error-handling | **Calls:** `resolve, mkdir, exists, sorted, _save_state, info` | Raises: `FileNotFoundError`
- `RAGMaintenanceManager.backup_index` (L115-L127): **Flow:** branching | **Calls:** `strftime, copytree, _save_state, info, exists, warning` | Raises: `FileNotFoundError`
- `RAGMaintenanceManager._run_script` (L129-L147): **Flow:** branching | **Calls:** `info, run, exists, FileNotFoundError, join, warning` | Raises: `FileNotFoundError`
- `RAGMaintenanceManager.rebuild_index` (L149-L157): **Flow:** branching | **Calls:** `_run_script, info`
- `RAGMaintenanceManager.evaluate` (L159-L171): **Flow:** sequential | **Calls:** `_run_script`
- `RAGMaintenanceManager.promote_or_rollback` (L173-L211): **Flow:** branching | **Calls:** `get, append, _save_state, Path, lower, isoformat`
- `parse_args` (L214-L257): **Flow:** sequential | **Calls:** `ArgumentParser, add_argument, parse_args, Path`
- `main` (L260-L283): **Flow:** branching | **Calls:** `parse_args, RAGMaintenanceManager, exists, rebuild_index, promote_or_rollback, ingest_and_deduplicate`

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
- `build_repo_map` (L104-L271): **Flow:** iteration, branching, error-handling | **Calls:** `resolve, sorted, extend, write_text, rglob, any`

### `retrieve_context_rag.py`
- `retrieve_similar_emails` (L8-L33): **Flow:** iteration | **Calls:** `PersistentClient, get_collection, query, append`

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
- `create_test_file` (L8-L15): **Flow:** sequential | **Calls:** `write_text`
- `main` (L18-L110): **Flow:** context/I-O, error-handling | **Calls:** `TemporaryDirectory, Path, mkdir, create_test_file, run_tests, AssertionError` | Raises: `AssertionError`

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

### `test_isolated_workspace_manager.py`
- `main` (L8-L102): **Flow:** context/I-O, error-handling | **Calls:** `TemporaryDirectory, Path, mkdir, write_text, create_isolated_workspace, exists` | Raises: `AssertionError`

### `test_repair_orchestrator.py`
- `main` (L12-L131): **Flow:** context/I-O, iteration | **Calls:** `TemporaryDirectory, Path, mkdir, write_text, copytree, run_repair_cycle`

### `workflow_studio.py`
- `ApprovalDialog.__init__` (L177-L215): **Flow:** sequential | **Calls:** `__init__, setWindowTitle, resize, QVBoxLayout, QLabel, addWidget`
- `EmailFetchWorker.__init__` (L222-L225): **Flow:** sequential | **Calls:** `__init__, super`
- `EmailFetchWorker.run` (L227-L232): **Flow:** error-handling | **Calls:** `fetch_recent_emails, emit, format_exc`
- `LogHealthWorker.__init__` (L239-L243): **Flow:** sequential | **Calls:** `__init__, super`
- `LogHealthWorker.run` (L245-L254): **Flow:** error-handling | **Calls:** `check_all_projects_health, emit, format_exc`
- `WorkflowWorker.__init__` (L262-L279): **Flow:** sequential | **Calls:** `__init__, Event, super`
- `WorkflowWorker.set_approval_decision` (L281-L283): **Flow:** sequential | **Calls:** `none`
- `WorkflowWorker._approval_callback` (L285-L289): **Flow:** sequential | **Calls:** `clear, emit, wait`
- `WorkflowWorker.run` (L291-L310): **Flow:** error-handling, branching | **Calls:** `emit, process_email, process_maintenance_email, format_exc`
- `WorkflowStudio.__init__` (L314-L328): **Flow:** sequential | **Calls:** `__init__, setWindowTitle, resize, _build_ui, _load_config, super`
- `WorkflowStudio._build_ui` (L330-L500): **Flow:** sequential | **Calls:** `QWidget, setCentralWidget, QVBoxLayout, setContentsMargins, setSpacing, QHBoxLayout`
- `WorkflowStudio._set_status` (L502-L506): **Flow:** sequential | **Calls:** `setText, setObjectName, unpolish, polish, style`
- `WorkflowStudio._browse_workspace` (L508-L511): **Flow:** branching | **Calls:** `getExistingDirectory, text, setText`
- `WorkflowStudio._load_config` (L513-L527): **Flow:** branching, error-handling | **Calls:** `copy, exists, setCurrentText, setText, setPlainText, _apply_env_vars`
- `WorkflowStudio._apply_env_vars` (L529-L533): **Flow:** branching | **Calls:** `strip, text`
- `WorkflowStudio._save_config` (L535-L554): **Flow:** error-handling | **Calls:** `write_text, _apply_env_vars, _set_status, loads, currentText, strip`
- `WorkflowStudio._fetch_emails` (L556-L571): **Flow:** sequential | **Calls:** `setEnabled, _set_status, QThread, EmailFetchWorker, moveToThread, connect`
- `WorkflowStudio._on_emails_fetched` (L573-L593): **Flow:** branching, iteration | **Calls:** `setEnabled, blockSignals, clear, _set_status, _load_email_into_editor, addItem`
- `WorkflowStudio._on_email_selected` (L595-L598): **Flow:** branching | **Calls:** `itemData, _load_email_into_editor`
- `WorkflowStudio._load_email_into_editor` (L600-L602): **Flow:** sequential | **Calls:** `setPlainText, format_email_for_editor`
- `WorkflowStudio._on_email_fetch_failed` (L604-L612): **Flow:** sequential | **Calls:** `setEnabled, _set_status, setPlainText, warning`
- `WorkflowStudio._check_log_health` (L614-L639): **Flow:** branching | **Calls:** `loads, setEnabled, _set_status, QThread, LogHealthWorker, moveToThread`
- `WorkflowStudio._on_log_health_finished` (L641-L646): **Flow:** sequential | **Calls:** `setEnabled, _set_status, setPlainText, setCurrentWidget, format_health_report_text, dumps`
- `WorkflowStudio._on_log_health_failed` (L648-L652): **Flow:** sequential | **Calls:** `setEnabled, _set_status, setPlainText, critical`
- `WorkflowStudio._run_workflow` (L654-L689): **Flow:** branching | **Calls:** `strip, loads, currentData, setEnabled, _set_status, QThread`
- `WorkflowStudio._handle_approval_prompt` (L691-L695): **Flow:** branching | **Calls:** `ApprovalDialog, exec, set_approval_decision`
- `WorkflowStudio._on_workflow_finished` (L697-L719): **Flow:** branching | **Calls:** `setEnabled, _set_status, setPlainText, setText, get, dumps`
- `WorkflowStudio._on_workflow_failed` (L721-L725): **Flow:** sequential | **Calls:** `setEnabled, _set_status, setPlainText, critical`
- `WorkflowStudio._copy_response` (L727-L729): **Flow:** sequential | **Calls:** `setText, _set_status, toPlainText, clipboard`
- `main` (L732-L738): **Flow:** sequential | **Calls:** `QApplication, setFont, setStyleSheet, WorkflowStudio, show, exit`
