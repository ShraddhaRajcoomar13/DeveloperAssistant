"""test_excel_db_pull.py — LLM-free validation of the DB pull safety model.

Run from DeveloperAssistant/:
    python test_excel_db_pull.py

Tests:
  1. check_read_only rejects writes (INSERT/UPDATE/DELETE/DROP/EXEC/MERGE/INTO)
  2. check_read_only accepts plain SELECT and CTE
  3. Multi-statement SQL is rejected
  4. write_range writes literal values
  5. write_range rejects formulas (would be injection)
  6. write_range rejects shape mismatch
  7. The sandbox still strips connections after a DB pull
"""
from __future__ import annotations
import shutil
import tempfile
from pathlib import Path

import openpyxl

from excel_db_pull import check_read_only
from excel_modification_agent import ExcelModificationError, _op_write_range
from excel_sandbox import strip_external_connections, verify_unconnected


def _assert(cond, msg):
    if not cond:
        raise AssertionError(msg)


def test_read_only_accepts():
    for sql in (
        "SELECT * FROM dbo.Users",
        "select id, name from Products where id = ?",
        "WITH x AS (SELECT * FROM A) SELECT * FROM x",
        "SELECT TOP 10 * FROM Orders ORDER BY id DESC",
    ):
        ok, reason = check_read_only(sql)
        _assert(ok, f"SELECT should pass: {sql!r} → {reason!r}")
    print("  [1/7] read-only accepts SELECT / CTE: OK")


def test_read_only_rejects():
    for sql in (
        "INSERT INTO x VALUES (1)",
        "UPDATE x SET y = 1",
        "DELETE FROM x",
        "DROP TABLE x",
        "TRUNCATE TABLE x",
        "ALTER TABLE x ADD y INT",
        "EXEC sp_who",
        "EXECUTE proc",
        "MERGE INTO x",
        "SELECT * INTO new_table FROM x",
        "SELECT 1; DELETE FROM x",
        "SELECT * FROM OPENROWSET('...')",
        "WITH x AS (SELECT 1) INSERT INTO y SELECT * FROM x",
    ):
        ok, _ = check_read_only(sql)
        _assert(not ok, f"Should reject: {sql!r}")
    print("  [2/7] read-only rejects write/DDL/multi-statement: OK")


def test_write_range_values():
    tmp = Path(tempfile.mkdtemp())
    try:
        wb_path = tmp / "t.xlsx"
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Data"
        for r in range(1, 4):
            ws.cell(row=r, column=1).value = f"row{r}"
        wb.save(wb_path)
        wb.close()

        wb = openpyxl.load_workbook(wb_path)
        _op_write_range(wb["Data"], {
            "range": "B1:C3",
            "values": [[1, "a"], [2, "b"], [3, "c"]],
        })
        _assert(wb["Data"]["B1"].value == 1, "B1 not written")
        _assert(wb["Data"]["C3"].value == "c", "C3 not written")
        wb.close()
        print("  [3/7] write_range writes literal values: OK")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def test_write_range_rejects_formulas():
    wb = openpyxl.Workbook()
    ws = wb.active
    try:
        _op_write_range(ws, {
            "range": "A1:A1",
            "values": [['=HYPERLINK("http://evil")']],
        })
        raise AssertionError("write_range should have rejected formula")
    except ExcelModificationError as exc:
        _assert("formula" in str(exc).lower(), f"Wrong error: {exc}")
    print("  [4/7] write_range rejects formula injection: OK")


def test_write_range_shape_mismatch():
    wb = openpyxl.Workbook()
    ws = wb.active
    try:
        _op_write_range(ws, {
            "range": "A1:B2",
            "values": [[1, 2], [3, 4], [5, 6]],
        })
        raise AssertionError("write_range should have rejected shape mismatch")
    except ExcelModificationError as exc:
        _assert("shape" in str(exc).lower() or "mismatch" in str(exc).lower(),
                f"Wrong error: {exc}")
    print("  [5/7] write_range rejects shape mismatch: OK")


def test_sandbox_unaffected_by_db_pull():
    """The sandbox works the same whether or not a DB pull happened — the pull
    is external to the workbook, so the file we sandbox never had a connection."""
    tmp = Path(tempfile.mkdtemp())
    try:
        wb_path = tmp / "t.xlsx"
        wb = openpyxl.Workbook()
        wb.active.title = "Data"
        wb.save(wb_path)
        wb.close()

        strip_external_connections(wb_path)
        ok, issues = verify_unconnected(wb_path)
        _assert(ok and not issues, f"Sandbox broken: {issues}")
        print("  [6/7] sandbox still works after DB pull integration: OK")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def test_no_config_means_no_queries():
    import excel_db_pull as db
    old = db.CONFIG_PATH
    db.CONFIG_PATH = Path("/nonexistent/excel_db_config.json")
    try:
        result = db.run_query("anything", "SELECT 1")
        _assert(result["error"], "Expected error for missing config")
        _assert("pyodbc" in result["error"].lower() or "unknown" in result["error"].lower()
                or "cannot" in result["error"].lower(),
                f"Unexpected error: {result['error']}")
        print("  [7/7] missing config refuses queries cleanly: OK")
    finally:
        db.CONFIG_PATH = old


def main():
    print("Excel DB pull — LLM-free safety validation")
    test_read_only_accepts()
    test_read_only_rejects()
    test_write_range_values()
    test_write_range_rejects_formulas()
    test_write_range_shape_mismatch()
    test_sandbox_unaffected_by_db_pull()
    test_no_config_means_no_queries()
    print("\nAll seven checks hold.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
