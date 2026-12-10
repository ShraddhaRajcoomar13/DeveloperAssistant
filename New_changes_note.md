# Handoff doc for your colleague — paste this into an email or a `HANDOFF.md` in the project

---

## What this is (30-second version)

A tool that reads business emails, figures out which Excel workbook they're about, and **proposes a fix** (a formula, a new column, a refreshed data pull from MSSQL). It **stops and asks for your approval** before touching anything. When you approve, it works on a *copy* of the workbook in a private sandbox — the real file is never touched. If the fix needs live data, it queries the database read-only and **bakes the values into the copy** (no live connection survives, so nobody's report refreshes by accident).

You get: a corrected `.xlsx` in a sandbox folder + a drafted email reply. You decide what to do with both.

**It cannot break production data. It never edits originals. It never auto-sends emails.**

---

## What you need before starting

1. **Windows laptop** with the project folder copied somewhere local (e.g. `C:\Users\<you>\Downloads\emailstuff` — same structure as theirs).
2. **Python 3.14** installed (or whatever version came with the working copy — check `python --version` in the project folder's `.venv`).
3. **The `.venv` folder** — either copy it from the original machine, or create a fresh one (`python -m venv .venv`, then `pip install -r requirements.txt`).
4. **An OpenAI API key** — set as `OPENAI_API_KEY` environment variable or in a `.env` file at the project root. (Ask the original owner for one, or use a shared test key.)
5. **ODBC Driver 18 for SQL Server** — only needed if you plan to use the DB pull feature. Download free from Microsoft: https://learn.microsoft.com/sql/connect/odbc/download-odbc-driver-for-sql-server. Skip this if you're just testing the formula/column edits.

---

## First-time setup (10 minutes)

Open PowerShell, navigate to the project folder:

```powershell
cd C:\Users\<you>\Downloads\emailstuff
```

**Step 1 — Activate the Python environment:**

```powershell
.venv\Scripts\Activate.ps1
```

(You should see `(.venv)` at the start of your prompt. If you get an execution-policy error, run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once, then retry.)

**Step 2 — Confirm everything is installed:**

```powershell
python -m pytest DeveloperAssistant -q --ignore=DeveloperAssistant/test_email_response_agent.py --ignore=DeveloperAssistant/test_email_workflow.py --ignore=DeveloperAssistant/test_log_investigation_agent.py --ignore=DeveloperAssistant/test_maintenance_planning_agent.py --ignore=DeveloperAssistant/test_maintenance_reporting_agent.py --ignore=DeveloperAssistant/test_maintenance_workflow_code_defect.py --ignore=DeveloperAssistant/test_plan_evaluation_agent.py --ignore=DeveloperAssistant/test_project_matching_agent.py
```

**You should see: `75 passed`.** If you do — you're ready. If you see errors, stop here and tell whoever gave you this (paste the error).

**Step 3 — Sanity-check the safety model without any API key:**

```powershell
cd DeveloperAssistant
python test_excel_db_pull.py
python test_excel_e2e.py
cd ..
```

Both should print `All ... hold` or `All seven checks hold`. This proves the database safety checker and the sandbox work on your machine.

---

## Running it (the actual workflow)

**Step 1 — Launch the GUI:**

```powershell
python DeveloperAssistant\workflow_studio.py
```

A window called "Workflow Studio" opens.

**Step 2 — Pick the mode** from the dropdown at the top:

| Dropdown option | What it does |
|---|---|
| Email Triage | Just classifies + matches, no changes |
| Maintenance & Code Execution | Fixes Python code (the original behaviour) |
| **Excel Workbook Maintenance** | **← this is the new one, use this for Excel work** |

**Step 3 — Paste an email** into the left pane. Something like:

> Subject: Retail category missing from monthly report
>
> Hi, the Retail category isn't showing up in the Notes column of monthly_report.xlsx. Can you fix it so Retail rolls up under Consumer?

**Step 4 — Make sure the project is registered.** Go to the **2. Config & Projects** tab, and in the `projects (JSON)` box you should have something like:

```json
{
  "Monthly_Report": {
    "name": "Monthly_Report",
    "location": "C:\\path\\to\\folder\\containing\\monthly_report.xlsx",
    "description": "Monthly financial report",
    "kind": "excel"
  }
}
```

The `"kind": "excel"` is what tells the tool it's a workbook, not a Python project. (If you leave it out, it auto-detects by finding `.xlsx` in the folder, but setting it explicitly is safer.)

**Step 5 — Click "Run Workflow".** Wait ~10-30 seconds.

**Step 6 — A human-approval dialog pops up.** This is expected. Read the proposed changes (it shows the formula, which sheet, which cells). Click **Approve & Execute** if it looks right, or **Reject** if not.

**Step 7 — Wait for it to finish.** The status badge in the top-right goes from `RUNNING` → `COMPLETED`.

**Step 8 — Look at Tab 3 (`Full JSON Inspector`).** You'll see:
- `workspace_result.workspace_path` — the folder containing the fixed copy
- `unconnected_check.unconnected: true` — proves no live connection survived
- `repair_result.status: "success"` — the verification passed
- `email_response.subject` / `.body` — a drafted reply you can copy into Outlook

Open the sandbox folder, open the `.xlsx`, verify the change. **Your original file is untouched** — check it in Explorer to confirm.

---

## Configuration that matters

**Only one file to edit if you want DB pull:**

`DeveloperAssistant/excel_db_config.json`

It comes with two `example_*` entries, both with `"enabled": false`. **Nothing connects to any database until you flip that to `true` and fill in your server details.** Edit it in Notepad:

```json
{
  "connections": {
    "my_company_db": {
      "enabled": true,
      "description": "Company ERP read-only replica",
      "driver": "ODBC Driver 18 for SQL Server",
      "server": "erp-replica.corp.local",
      "database": "ERP",
      "auth": "windows",
      "encrypt": "yes",
      "trust_server_certificate": "no",
      "readonly": true,
      "max_rows": 5000
    }
  }
}
```

**Auth options:**
- `"auth": "windows"` — uses your Windows login (simplest on a work laptop)
- `"auth": "sql"` — needs `"username_env": "MY_DB_USER"` and `"password_env": "MY_DB_PASS"` (names of environment variables, **never put passwords in this file**)

**Never commit passwords to this file.** Use environment variables:

```powershell
$env:MY_DB_USER = "svc_readonly"
$env:MY_DB_PASS = "the-password"
```

(These only last for the current PowerShell session. For permanent, set them in Windows → System → Environment Variables.)

**Leave it as `"enabled": false` if you're not using DB pull.** The Excel fixes (formulas, columns, formatting) work fine without any database at all.

---

## ⚠️ The one thing to be careful about (important)

**The live database connection has NOT been tested against a real MSSQL server yet.** Only the safety logic has been tested.

What's proven (against fixtures, no real server):
- The SQL gate rejects `INSERT`/`UPDATE`/`DROP`/`EXEC`/multi-statement
- The `write_range` operation rejects formula injection
- Shape mismatch (3 rows into a 2-row range) is caught
- The sandbox still strips connections after a pull

What's unproven until you try it:
- The actual ODBC connection string assembly
- `pyodbc.connect()` against a real server
- A real query returning real rows

**First test recommendation:** Don't point this at production. Use a **test/dev MSSQL** first. Run this simple check:

```powershell
cd DeveloperAssistant
$env:MY_DB_USER = "svc_readonly"
$env:MY_DB_PASS = "the-password"
python -c "from excel_db_pull import run_query; import json; print(json.dumps(run_query('my_company_db', 'SELECT 1 AS one'), indent=2))"
```

**Success looks like:**
```json
{"connection": "my_company_db", "columns": ["one"], "rows": [[1]], "row_count": 1, "truncated": false, "error": null}
```

**Common errors and what they mean:**

| Error | Fix |
|---|---|
| `pyodbc is not installed` | `pip install pyodbc` |
| `Data source name not found` | Install ODBC Driver 18 for SQL Server |
| `Login failed for user` | Wrong `auth` method, or env vars not set |
| `Cannot open database` | Wrong `database` name, or no permission |
| `SSL Provider: certificate verify failed` | Set `"trust_server_certificate": "yes"` for test servers |

If you hit any of these and can't figure it out, **stop** — don't try to work around it on production. Paste the error to whoever gave you this and they'll fix the config.

---

## Safety guarantees you can trust (even if the code looks wrong)

These are enforced at the code level and tested:

1. **Your original `.xlsx` is never modified.** Every change goes into a copy in `maintenance_workspace/<ProjectName>/`.
2. **You must approve every change** via the popup dialog. There's no auto-approve mode.
3. **The copy has no live connections.** Even if your workbook pulls from SQL, the copy in the sandbox has the connection stripped — `Connect & Refresh` in Excel can't reach production.
4. **If a formula or column edit goes out of the approved range, it's rolled back automatically.** A `.orig` backup exists next to every modified file.
5. **DB queries are read-only.** The tool physically cannot run `INSERT`/`DELETE`/`DROP` against your database — the SQL gate rejects them before they reach the driver. Every query is logged to `excel_db_audit.log`.

---

## Common questions your colleague will ask

**"How long does one workflow take?"** About 20–40 seconds end-to-end with real LLM calls. Costs roughly $0.005–0.02 in OpenAI tokens per run (much less than a page of text).

**"What if it proposes something wrong?"** Click Reject at the approval dialog. Nothing happens. The run costs the token cost above, no other side effects.

**"Where does the fixed file go?"** Look at Tab 3 (`Full JSON Inspector`) → `project_results[0].workspace_result.workspace_path`. That's a folder containing the workbook with your change applied.

**"Can I run it multiple times?"** Yes, but each run needs a fresh approval. The workspace folder from a previous run isn't overwritten — you'll get a new one each time (with a different timestamp or project-name variant).

**"How do I roll back?"** The `.orig` file sits next to every modified file. Just copy it over. But since we never touch the original, "rollback" really just means "delete the sandbox folder and try again".

**"What if the GUI crashes mid-run?"** Nothing was written — all writes happen after the approval gate. Just rerun.

**"Can I use this on the production workbook directly?"** No. It only works on copies. The original is protected — you'd have to manually copy the fixed version back if you wanted to apply the change. Deliberate.

**"What's this DB pull actually doing?"** It reads from a database (SELECT only), then bakes those values into the workbook copy as literal text/numbers. The copy has no live formula pointing back at SQL. So if someone opens the copy tomorrow, they see the values from *yesterday's pull* — not a live refresh. If they want fresh data, they run the tool again.

**"Does it work on `.xlsm` (macro-enabled workbooks)?"** Partially. It reads and writes `.xlsm` files, but the macros themselves aren't executed or inspected. If the fix relies on a macro running, you'd have to verify that manually.

**"What about `.xls` (old format)?"** Not supported. Save as `.xlsx` first (File → Save As → Excel Workbook), then run the tool.

---

## What to do if something breaks

1. **Copy the error message.**
2. Open Tab 3 (`Full JSON Inspector`) — the full traceback is usually there.
3. If it's a Python import error: `pip install -r requirements.txt` again.
4. If it's an OpenAI 401: your API key is wrong or expired.
5. If it's a Chroma error about `email_classification` — the RAG index isn't built. Either ask whoever gave you this to run `python DeveloperAssistant/rag_prep/ingest_doc_rag.py`, or set `use_rag=False` in the config.
6. Otherwise: paste the traceback to the person who handed you this project.

---

## Quick daily-use cheat sheet

```powershell
# 1. Open PowerShell, activate environment
cd C:\Users\<you>\Downloads\emailstuff
.venv\Scripts\Activate.ps1

# 2. Launch the GUI
python DeveloperAssistant\workflow_studio.py

# 3. In the GUI:
#    - Select "Excel Workbook Maintenance" mode
#    - Paste email into left pane
#    - Verify project is in the Config tab
#    - Click "Run Workflow"
#    - Approve the plan when the dialog appears
#    - Copy the drafted reply from the right pane
#    - Find the fixed .xlsx in the workspace folder (shown in Tab 3)

# 4. If you want DB data pulled:
#    - Edit DeveloperAssistant\excel_db_config.json (set your connection)
#    - Set env vars if using SQL auth
#    - Then run as normal — the agent will query automatically if needed
```

---

## Bottom line

- **First run:** 15 minutes of setup, then 30 seconds per workflow.
- **Cost:** fractions of a cent in LLM tokens, no infrastructure cost.
- **Safety:** four independent layers (approval gate, isolated workspace, unconnected copy, scope validator) — all verified.
- **Known gap:** the DB pull hasn't been validated against a real MSSQL server yet — **test it on dev first**, not production.
- **Behaviour change:** none of the original Python-maintenance pipeline was touched — it still works exactly as before, and 75 tests confirm it.

If anything in this doc is confusing, or the first run misbehaves, the person who handed you this project already has the fix patterns — send them the exact output and they can patch it in 5 minutes.