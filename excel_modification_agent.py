"""Apply scoped Excel operations with structural-scope validation."""
from __future__ import annotations
import os
import tempfile
import shutil
from pathlib import Path
from typing import Any
import openpyxl
from openpyxl.utils import column_index_from_string, get_column_letter, range_boundaries


class ExcelModificationError(RuntimeError): pass


def _resolve_workbook(workspace: Path, workbook_rel: str) -> Path:
    root = Path(workspace).resolve()
    p = (root / workbook_rel).resolve()
    if root != p and root not in p.parents:
        raise ExcelModificationError(f"Workbook escapes workspace: {p}")
    if not p.is_file(): raise ExcelModificationError(f"Workbook not found: {p}")
    return p


def _approved_cells(approved_ranges):
    cells = set()
    for sheet, rng in approved_ranges:
        mc, mr, xc, xr = range_boundaries(rng)
        for r in range(mr, xr + 1):
            for c in range(mc, xc + 1):
                cells.add((sheet, r, c))
    return cells


def _load_workbook_any(path):
    """Load a workbook regardless of file extension.

    openpyxl rejects suffixes like .orig / .post_insert even when the file
    is a valid ZIP. For unsupported suffixes, stage a temp .xlsx copy and
    load that — the Workbook object is fully in memory once load returns.
    """
    p = Path(path)
    if p.suffix.lower() in {".xlsx", ".xlsm", ".xltx", ".xltm"}:
        return openpyxl.load_workbook(p, data_only=False)
    fd, tmp = tempfile.mkstemp(suffix=".xlsx")
    os.close(fd)
    try:
        shutil.copy2(p, tmp)
        return openpyxl.load_workbook(tmp, data_only=False)
    finally:
        Path(tmp).unlink(missing_ok=True)


def validate_scope_unchanged(original, modified, approved_ranges):
    approved = _approved_cells(approved_ranges)
    wb_o = _load_workbook_any(original)
    wb_m = _load_workbook_any(modified)
    violations = []
    try:
        for sheet in wb_o.sheetnames:
            if sheet not in wb_m.sheetnames:
                violations.append(f"sheet removed: {sheet}"); continue
            ws_o, ws_m = wb_o[sheet], wb_m[sheet]
            rows = max(ws_o.max_row, ws_m.max_row)
            cols = max(ws_o.max_column, ws_m.max_column)
            for r in range(1, rows + 1):
                for c in range(1, cols + 1):
                    if (sheet, r, c) in approved: continue
                    co, cm = ws_o.cell(row=r, column=c), ws_m.cell(row=r, column=c)
                    if co.value != cm.value:
                        violations.append(f"{sheet}!{get_column_letter(c)}{r}: {co.value!r} -> {cm.value!r}")
                        if len(violations) > 50: return violations
                    elif co.number_format != cm.number_format:
                        violations.append(f"{sheet}!{get_column_letter(c)}{r}: numfmt {co.number_format!r} -> {cm.number_format!r}")
                        if len(violations) > 50: return violations
    finally:
        wb_o.close(); wb_m.close()
    return violations


def _snapshot(ws):
    return {(r, c): ws.cell(row=r, column=c).value
            for r in range(1, ws.max_row + 1)
            for c in range(1, ws.max_column + 1)}


def _validate_insert_shift(snapshot, ws, op):
    issues = []
    sheet = op["sheet"]
    new_idx = column_index_from_string(op["after_column"].rstrip(":")) + 1
    if ws.cell(row=1, column=new_idx).value != op.get("header", ""):
        issues.append(f"{sheet}!{get_column_letter(new_idx)}1: header mismatch")
    for (r, c), v in snapshot.items():
        if c < new_idx:
            if ws.cell(row=r, column=c).value != v:
                issues.append(f"{sheet}!{get_column_letter(c)}{r}: left of insert changed")
        else:
            if ws.cell(row=r, column=c + 1).value != v:
                issues.append(f"{sheet}!{get_column_letter(c + 1)}{r}: shift mismatch")
        if len(issues) > 30: break
    return issues


def _op_replace_formula(ws, op):
    f = op["new_formula"]
    if not isinstance(f, str) or not f.startswith("="):
        raise ExcelModificationError("new_formula must start with '='")
    mc, mr, xc, xr = range_boundaries(op["range"])
    for r in range(mr, xr + 1):
        for c in range(mc, xc + 1):
            ws.cell(row=r, column=c).value = f


def _op_insert_column(ws, op):
    after = column_index_from_string(op["after_column"].rstrip(":"))
    new_idx = after + 1
    ws.insert_cols(new_idx)
    ws.cell(row=1, column=new_idx).value = op.get("header", "")
    f = op.get("formula")
    if f:
        for r in range(2, ws.max_row + 1):
            ws.cell(row=r, column=new_idx).value = f.replace("{row}", str(r))


def _op_add_validation(ws, op):
    from openpyxl.worksheet.datavalidation import DataValidation
    dv = DataValidation(type=op.get("validation_type", "list"),
                        formula1=op.get("formula1"), formula2=op.get("formula2"),
                        allow_blank=True)
    dv.add(op["range"])
    ws.add_data_validation(dv)


def _op_rename_sheet(wb, op): wb[op["from"]].title = op["to"]


def _op_set_column_format(ws, op):
    c = column_index_from_string(op["column"].rstrip(":"))
    for r in range(1, ws.max_row + 1):
        ws.cell(row=r, column=c).number_format = op["number_format"]


def _op_write_range(ws, op):
    """Write literal values into a range. Formulas rejected (injection vector)."""
    values = op["values"]
    if not isinstance(values, list) or not all(isinstance(r, list) for r in values):
        raise ExcelModificationError("values must be a list of lists")

    mc, mr, xc, xr = range_boundaries(op["range"])
    expected_rows = xr - mr + 1
    expected_cols = xc - mc + 1
    got_rows = len(values)
    got_cols = len(values[0]) if values else 0
    if got_rows != expected_rows or any(len(r) != expected_cols for r in values):
        raise ExcelModificationError(
            f"write_range values shape mismatch: expected {expected_rows}x{expected_cols}, "
            f"got {got_rows}x{got_cols}"
        )

    for ri, row in enumerate(values):
        for ci, val in enumerate(row):
            if isinstance(val, str) and val.startswith("="):
                raise ExcelModificationError(
                    f"write_range cannot inject formulas: {val!r}. Use replace_formula."
                )
            ws.cell(row=mr + ri, column=mc + ci).value = val


_HANDLERS = {
    "replace_formula":   _op_replace_formula,
    "insert_column":     _op_insert_column,
    "add_validation":    _op_add_validation,
    "rename_sheet":      _op_rename_sheet,
    "set_column_format": _op_set_column_format,
    "write_range": _op_write_range,
}
_WB_LEVEL = {"rename_sheet"}


def _apply(wb, op):
    t = op.get("type")
    if t not in _HANDLERS: raise ExcelModificationError(f"Unsupported operation: {t}")
    _HANDLERS[t](wb, op) if t in _WB_LEVEL else _HANDLERS[t](wb[op["sheet"]], op)


def _approved_ranges_from_other_ops(ops):
    approved = []
    for op in ops:
        t = op.get("type")
        if t == "replace_formula":  approved.append((op["sheet"], op["range"]))
        elif t == "add_validation": approved.append((op["sheet"], op["range"]))
        elif t == "set_column_format":
            col = op["column"].rstrip(":")
            approved.append((op["sheet"], f"{col}1:{col}1048576"))
        elif t == "write_range":
            approved.append((op["sheet"], op["range"]))
    return approved


def modify_excel_workbook(workspace_path, maintenance_plan, evaluation=None):
    workspace = Path(workspace_path)
    plan = maintenance_plan.get("maintenance_plan", maintenance_plan)
    if not plan.get("operations"):
        return {"status": "no_changes", "reason": "plan has no operations",
                "files_modified": []}

    workbook_rel = plan.get("workbook")
    if not workbook_rel: raise ExcelModificationError("plan is missing 'workbook'")

    target = _resolve_workbook(workspace, workbook_rel)
    backup = target.with_suffix(target.suffix + ".orig")
    shutil.copy2(target, backup)

    try:
        insert_ops = [op for op in plan["operations"] if op.get("type") == "insert_column"]
        other_ops = [op for op in plan["operations"] if op.get("type") != "insert_column"]

        baseline = backup
        if insert_ops:
            wb = openpyxl.load_workbook(target, keep_vba=target.suffix.lower() == ".xlsm")
            for op in insert_ops:
                snap = _snapshot(wb[op["sheet"]])
                _apply(wb, op)
                shift_issues = _validate_insert_shift(snap, wb[op["sheet"]], op)
                if shift_issues:
                    raise ExcelModificationError(
                        f"insert_column scope violation: {shift_issues[:8]}")
            wb.save(target); wb.close()
            baseline = target.with_suffix(target.suffix + ".post_insert")
            shutil.copy2(target, baseline)

        if other_ops:
            wb = openpyxl.load_workbook(target, keep_vba=target.suffix.lower() == ".xlsm")
            for op in other_ops:
                _apply(wb, op)
            wb.save(target); wb.close()

        violations = validate_scope_unchanged(
            baseline, target, _approved_ranges_from_other_ops(other_ops))
        if violations:
            shutil.copy2(backup, target)
            raise ExcelModificationError(
                f"Scope violation — original restored. Out-of-scope changes: {violations[:8]}")

        return {"status": "completed", "workbook": workbook_rel,
                "operations_applied": len(plan["operations"]),
                "backup_path": str(backup),
                "files_modified": [{"file": workbook_rel, "backup": str(backup)}]}
    except Exception:
        if backup.exists(): shutil.copy2(backup, target)
        raise
