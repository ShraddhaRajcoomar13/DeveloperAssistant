"""Independent evaluation of an Excel maintenance plan.

Allows `write_range` (literal values, e.g. baked from a read-only DB pull).
Still blocks any op that would create a live connection, QueryTable, external
link, or Power Query.
"""
from __future__ import annotations
import json
import os
from openai import OpenAI

OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4.1-mini-2025-04-14")

SYSTEM_INSTRUCTIONS = """
You are an independent Excel Maintenance Plan Evaluator.

Judging criteria — REJECT when any operation:
  * creates a NEW external connection, QueryTable, external link, or Power Query
    (write_range and replace_formula are safe — they write literal values / formulas
     that reference only workbook cells)
  * is not in {replace_formula, write_range, insert_column, add_validation,
              rename_sheet, set_column_format}
  * is missing required fields (write_range needs `values`; replace_formula needs `new_formula`)
  * targets a workbook path that escapes the project (absolute or ../)
  * write_range `values` contains any string starting with '=' (formula injection)
  * write_range exceeds 5000 rows or 50 columns

APPROVE when code_change_required is a bool, workbook is relative, all ops are safe,
and write_range values are all non-formula literals.

Return JSON:
{"decision":"APPROVE"|"REJECT","implementation_allowed":bool,
 "evaluation_summary":"...","strengths":[],"issues":[],"required_changes":[],
 "safety_assessment":"..."}
"""


def evaluate_excel_plan(email, category, project, investigation, plan):
    client = OpenAI()
    resp = client.chat.completions.create(
        model=OPENAI_MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_INSTRUCTIONS},
            {"role": "user", "content": json.dumps({
                "email": email, "category": category,
                "project": project.get("name"),
                "investigation": investigation,
                "maintenance_plan": plan,
            })},
        ],
        response_format={"type": "json_object"}, temperature=0,
    )
    return json.loads(resp.choices[0].message.content or "{}")
