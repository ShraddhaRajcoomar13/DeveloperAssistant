"""Plan Excel workbook changes from an investigation.

Supports the `query_database` tool to pull live MSSQL data (read-only) and
bake it into the workbook via the `write_range` operation. The workbook
itself remains connection-free — data is baked as literal cell values.
"""
from __future__ import annotations
import json
import os
from openai import OpenAI

from excel_db_pull import HAS_PYODBC, list_connections, run_query

OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4.1-mini-2025-04-14")
MAX_PLANNING_STEPS = 6

SYSTEM_INSTRUCTIONS = """
You are an Excel Maintenance Planning Agent. Produce a machine-executable plan.

TOOLS (reply as JSON {"tool": "...", ...} to invoke; {"plan": {...}} to finish):
  query_database {"connection":"<name>","sql":"SELECT ...","params":[...],"max_rows":500}
                 (read-only MSSQL; use ? placeholders; only SELECT/CTE allowed)
  finish         {"plan": {<plan schema below>}}

PLAN SCHEMA:
{
  "code_change_required": true,
  "decision_reason": "...",
  "workbook": "<relative path>",
  "affected_files": [
    {"file":"<rel>","functions":["<op summary>"],"proposed_change":"...","reason":"..."}
  ],
  "implementation_steps": ["..."],
  "potential_side_effects": ["..."],
  "risks": ["..."],
  "testing_strategy": ["..."],
  "operations": [
    {"type":"replace_formula","sheet":"Data","range":"D2:D1000","new_formula":"=...","rationale":"..."},
    {"type":"write_range","sheet":"Data","range":"B2:B100","values":[[v1],[v2],...],"rationale":"..."},
    {"type":"insert_column","sheet":"Data","after_column":"D","header":"X","formula":"=...","rationale":"..."},
    {"type":"add_validation","sheet":"Data","range":"F2:F1000","validation_type":"list","formula1":"\\"Yes,No\\"","rationale":"..."},
    {"type":"rename_sheet","from":"Old","to":"New","rationale":"..."},
    {"type":"set_column_format","sheet":"Data","column":"E","number_format":"0.00%","rationale":"..."}
  ],
  "verification_steps": [
    {"type":"expect_headers","expected":[["Data","D","Category"]]}
  ],
  "manual_review_required": false
}

RULES:
- Operations apply SEQUENTIALLY. Sheet/range refers to workbook state at that moment.
- To pull fresh data from MSSQL:
    1. Call query_database(connection, sql, params) → returns columns+rows
    2. Emit write_range with those rows inlined as `values` (list of row-lists)
    3. NEVER store the SQL in the plan — only the baked values
- write_range values are LITERAL — never write formulas via write_range (use replace_formula).
- write_range size caps: 5000 rows × 50 columns per op. Split into multiple ops if larger.
- NEVER propose new connections, QueryTables, Power Query, or external links.
- NEVER propose live refreshes — the workbook must stay connection-free.
- code_change_required is true iff operations is non-empty.
- affected_files/implementation_steps/potential_side_effects/risks/testing_strategy must be populated.
"""


def _dispatch_tool(call):
    if call.get("tool") != "query_database":
        return {"error": f"Unknown tool: {call.get('tool')}"}
    if not HAS_PYODBC:
        return {"error": "pyodbc not installed — install with: pip install pyodbc"}
    try:
        return run_query(
            connection_name=call.get("connection"),
            sql=call.get("sql"),
            params=call.get("params"),
            max_rows=call.get("max_rows"),
        )
    except Exception as exc:
        return {"error": f"{type(exc).__name__}: {exc}"}


def _normalize_plan(plan):
    plan.setdefault("code_change_required", bool(plan.get("operations")))
    plan.setdefault("affected_files", [])
    if plan.get("operations") and not plan["affected_files"]:
        plan["affected_files"].append({
            "file": plan.get("workbook", ""),
            "functions": [op.get("type", "?") for op in plan["operations"]],
            "proposed_change": "Apply planned workbook operations",
            "reason": plan.get("decision_reason", ""),
        })
    return plan


def create_excel_maintenance_plan(email, category, project, investigation):
    client = OpenAI()
    available = list_connections() if HAS_PYODBC else []

    messages = [
        {"role": "system", "content": SYSTEM_INSTRUCTIONS},
        {"role": "user", "content": json.dumps({
            "email": email, "category": category,
            "project": project.get("name"),
            "investigation": investigation,
            "available_connections": available,
        })},
    ]

    final_plan = None
    for _ in range(MAX_PLANNING_STEPS):
        resp = client.chat.completions.create(
            model=OPENAI_MODEL, messages=messages,
            response_format={"type": "json_object"}, temperature=0,
        )
        raw = resp.choices[0].message.content or "{}"
        try:
            parsed = json.loads(raw)
        except json.JSONDecodeError:
            parsed = {"plan": {"decision_reason": f"LLM returned invalid JSON: {raw[:200]}"}}
            final_plan = parsed["plan"]
            break

        if "plan" in parsed:
            final_plan = parsed["plan"]
            break

        tool_result = _dispatch_tool(parsed)
        messages.append({"role": "assistant", "content": raw})
        messages.append({"role": "user",
                         "content": json.dumps({"tool_result": tool_result})})

    if final_plan is None:
        final_plan = {
            "code_change_required": False,
            "decision_reason": "Planning budget exhausted without a final plan.",
            "workbook": investigation.get("affected_sheets", [None])[0] or "",
            "operations": [],
        }

    return {"maintenance_plan": _normalize_plan(final_plan)}
