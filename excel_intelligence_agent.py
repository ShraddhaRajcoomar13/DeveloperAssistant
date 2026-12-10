"""Progressive discovery of Excel workbooks for maintenance agents."""
from __future__ import annotations
import json, os, re, zipfile
from pathlib import Path
from typing import Any
import openpyxl

OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4.1-mini-2025-04-14")
MAX_DISCOVERY_STEPS = 8
MAX_SAMPLE_CELLS = 40
MAX_SOURCE_CHARS = 14000

SYSTEM_INSTRUCTIONS = """
You are an Excel Workbook Intelligence Agent investigating .xlsx/.xlsm workbooks.

TOOLS (reply as JSON {"tool":"...", ...}):
  list_sheets        {"workbook":"<rel>"}
  describe_sheet     {"workbook":"<rel>","sheet":"<name>"}
  read_range         {"workbook":"<rel>","sheet":"<name>","range":"A1:F30","formulas":true}
  list_tables        {"workbook":"<rel>","sheet":"<name>"}   (sheet optional)
  list_defined_names {"workbook":"<rel>"}
  list_connections   {"workbook":"<rel>"}
  list_pivot_tables  {"workbook":"<rel>"}
  finish             {"answer":{...}}
  query_database     {"connection":"<name>","sql":"SELECT ...","params":[...],"max_rows":500}

Start from EXCEL_MAP.md if present; only open the workbook when needed.
Confirm header row + column letters before proposing formulas.
Call finish with:
{
  "issue_summary": "...",
  "affected_sheets": [...],
  "affected_ranges": ["Sheet!A1:F100", ...],
  "suspected_root_cause": "...",
  "recommended_operations": [
    {"type":"replace_formula","sheet":"...","range":"...","rationale":"..."},
    {"type":"insert_column","sheet":"...","after_column":"D","header":"...","rationale":"..."}
  ]
}
"""

def _root(project):
    loc = project.get("location") or project.get("path")
    if not loc: raise FileNotFoundError("project has no location/path")
    return Path(loc)

def read_excel_map(project_path):
    p = Path(project_path) / "EXCEL_MAP.md"
    if not p.exists(): raise FileNotFoundError(f"No EXCEL_MAP.md at {p}")
    return p.read_text(encoding="utf-8")[:MAX_SOURCE_CHARS]

def _wb_path(project_path, workbook):
    p = (Path(project_path) / workbook).resolve()
    if not p.is_file(): raise FileNotFoundError(f"Workbook not found: {p}")
    return p

def _list_sheets(project_path, workbook):
    wb = openpyxl.load_workbook(_wb_path(project_path, workbook), read_only=True, data_only=False)
    try: return [{"name": n, "state": wb[n].sheet_state} for n in wb.sheetnames]
    finally: wb.close()

def _describe_sheet(project_path, workbook, sheet):
    wb = openpyxl.load_workbook(_wb_path(project_path, workbook), read_only=True, data_only=False)
    try:
        ws = wb[sheet]
        hdr = next(ws.iter_rows(min_row=1, max_row=1), ())
        return {
            "name": sheet, "max_row": ws.max_row, "max_column": ws.max_column,
            "headers": [str(c.value) if c.value is not None else None for c in hdr[:40]],
            "tables": list(getattr(ws, "tables", {}).keys()),
            "auto_filter_ref": getattr(getattr(ws, "auto_filter", None), "ref", None),
        }
    finally: wb.close()

def _read_range(project_path, workbook, sheet, rng, formulas=True):
    wb = openpyxl.load_workbook(_wb_path(project_path, workbook), read_only=True, data_only=not formulas)
    try:
        ws = wb[sheet]
        cells, count = [], 0
        for row in ws[rng]:
            items = row if isinstance(row, tuple) else (row,)
            for cell in items:
                if count >= MAX_SAMPLE_CELLS: break
                cells.append({"coord": cell.coordinate,
                              "value": None if cell.value is None else str(cell.value)})
                count += 1
            if count >= MAX_SAMPLE_CELLS: break
        return {"sheet": sheet, "range": rng, "formulas_mode": formulas,
                "cells": cells, "truncated": count >= MAX_SAMPLE_CELLS}
    finally: wb.close()

def _list_tables(project_path, workbook, sheet=None):
    wb = openpyxl.load_workbook(_wb_path(project_path, workbook), data_only=False)
    try:
        out = []
        for name in wb.sheetnames:
            if sheet and name != sheet: continue
            for tname, tbl in getattr(wb[name], "tables", {}).items():
                out.append({"sheet": name, "name": tname,
                            "ref": getattr(tbl, "ref", str(tbl))})
        return out
    finally: wb.close()

def _list_defined_names(project_path, workbook):
    wb = openpyxl.load_workbook(_wb_path(project_path, workbook), data_only=False)
    try:
        out = []
        for name, dn in getattr(wb.defined_names, "items", lambda: [])():
            out.append({"name": name, "value": str(getattr(dn, "value", dn))})
        return out[:50]
    finally: wb.close()

def _list_connections(project_path, workbook):
    p = _wb_path(project_path, workbook)
    try:
        from excel_map import extract_connections
        return extract_connections(p)
    except Exception:
        out = []
        with zipfile.ZipFile(p, "r") as zf: names = zf.namelist()
        if any(n.lower() == "xl/connections.xml" for n in names):
            out.append({"type": "connection", "note": "connections.xml present"})
        for n in names:
            if n.lower().startswith("xl/externallinks/"):
                out.append({"type": "external_link", "part": n})
        return out

def _list_pivot_tables(project_path, workbook):
    p = _wb_path(project_path, workbook)
    with zipfile.ZipFile(p, "r") as zf:
        return [{"part": n} for n in zf.namelist()
                if re.match(r"xl/pivotCache/pivotCacheDefinition\d+\.xml$", n)]

def _query_database(call):
    try:
        from excel_db_pull import run_query, HAS_PYODBC
        if not HAS_PYODBC:
            return {"error": "pyodbc not installed; install with `pip install pyodbc`"}
        return run_query(
            connection_name=call.get("connection"),
            sql=call.get("sql"),
            params=call.get("params"),
            max_rows=call.get("max_rows"),
        )
    except Exception as exc:
        return {"error": f"{type(exc).__name__}: {exc}"}


def _dispatch(project_path, call):
    try:
        t, w = call.get("tool"), call.get("workbook")
        if t == "list_sheets":        return _list_sheets(project_path, w)
        if t == "describe_sheet":     return _describe_sheet(project_path, w, call.get("sheet"))
        if t == "read_range":         return _read_range(project_path, w, call.get("sheet"),
                                                          call.get("range", "A1:Z50"),
                                                          call.get("formulas", True))
        if t == "list_tables":        return _list_tables(project_path, w, call.get("sheet"))
        if t == "list_defined_names": return _list_defined_names(project_path, w)
        if t == "list_connections":   return _list_connections(project_path, w)
        if t == "list_pivot_tables":  return _list_pivot_tables(project_path, w)
        if t == "query_database":     return _query_database(call)
        return {"error": f"Unknown tool: {t}"}
    except Exception as exc:
        return {"error": f"{type(exc).__name__}: {exc}"}

def investigate_workbook(email, category, project, workbook_hint=None, max_steps=MAX_DISCOVERY_STEPS):
    from openai import OpenAI
    try: project_path = _root(project)
    except FileNotFoundError as exc:
        return {"error": str(exc), "project": project.get("name")}
    try: excel_map_text = read_excel_map(project_path)
    except FileNotFoundError: excel_map_text = "(no EXCEL_MAP.md — inspect workbook directly)"

    client = OpenAI()
    messages = [
        {"role": "system", "content": SYSTEM_INSTRUCTIONS},
        {"role": "user", "content": json.dumps({
            "email": email, "category": category, "project": project.get("name"),
            "workbook_hint": workbook_hint, "excel_map": excel_map_text,
        })},
    ]
    transcript, final = [], None
    for _ in range(max_steps):
        resp = client.chat.completions.create(
            model=OPENAI_MODEL, messages=messages,
            response_format={"type": "json_object"}, temperature=0,
        )
        raw = resp.choices[0].message.content or "{}"
        try: parsed = json.loads(raw)
        except json.JSONDecodeError: parsed = {"tool": "finish", "answer": {"issue_summary": raw}}
        if parsed.get("tool") == "finish":
            final = parsed.get("answer") or {}; break
        result = _dispatch(project_path, parsed)
        transcript.append({"call": parsed, "result": result})
        messages.append({"role": "assistant", "content": raw})
        messages.append({"role": "user", "content": json.dumps({"tool_result": result})})
    if final is None: final = {"issue_summary": "Discovery budget exhausted"}
    final["transcript"] = transcript
    final["project"] = project.get("name")
    return final
