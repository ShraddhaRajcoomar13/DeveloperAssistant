"""Verify a modified Excel workbook."""
from __future__ import annotations
import shutil, subprocess, tempfile
from pathlib import Path
import openpyxl

def _check_broken_refs(p):
    wb = openpyxl.load_workbook(p, data_only=False); issues = []
    try:
        for name in wb.sheetnames:
            for row in wb[name].iter_rows():
                for cell in row:
                    if isinstance(cell.value, str) and cell.value.startswith("=") \
                       and "#REF!" in cell.value:
                        issues.append(f"{name}!{cell.coordinate}: {cell.value}")
                        if len(issues) >= 20: return issues
    finally: wb.close()
    return issues

def _check_headers(p, expected):
    wb = openpyxl.load_workbook(p, data_only=False); issues = []
    try:
        for row in expected or []:
            if len(row) != 3: continue
            sheet, col, want = row
            if sheet not in wb.sheetnames: issues.append(f"missing sheet: {sheet}"); continue
            got = wb[sheet][f"{col}1"].value
            if str(got).strip() != str(want).strip():
                issues.append(f"{sheet}!{col}1 expected {want!r}, got {got!r}")
    finally: wb.close()
    return issues

def _recalc_lo(p, outdir):
    exe = shutil.which("soffice") or shutil.which("libreoffice")
    if not exe: return {"available": False}
    try:
        proc = subprocess.run(
            [exe, "--headless", "--convert-to", "xlsx", "--outdir", str(outdir), str(p)],
            capture_output=True, text=True, timeout=120,
        )
        return {"available": True, "returncode": proc.returncode,
                "stderr": (proc.stderr or "")[-500:]}
    except Exception as exc:
        return {"available": True, "error": f"{type(exc).__name__}: {exc}"}

def verify_workbook(p, plan):
    issues, warnings = [], []
    issues.extend(_check_broken_refs(p))
    for step in plan.get("verification_steps", []) or []:
        if isinstance(step, dict) and step.get("type") == "expect_headers":
            issues.extend(_check_headers(p, step.get("expected", [])))
    with tempfile.TemporaryDirectory() as td:
        recalc = _recalc_lo(p, Path(td))
        if not recalc.get("available"):
            warnings.append("LibreOffice not available — skipped live recalculation.")
        elif recalc.get("returncode", 0) != 0:
            issues.append(f"LibreOffice recalc failed: {recalc.get('stderr') or recalc.get('error')}")
    return {"passed": not issues, "issues": issues, "warnings": warnings}
