from __future__ import annotations

import base64
import io
import re
import struct
import sys
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

import numpy as np
import openpyxl
from openpyxl.utils import get_column_letter, range_boundaries
import pandas as pd

SKIP_DIRS = {
    ".git",
    ".venv",
    "venv",
    "__pycache__",
    "node_modules",
    ".tox",
    "dist",
    "build",
    ".mypy_cache",
    ".pytest_cache",
}
EXCEL_EXTS = {".xlsx", ".xlsm"}

try:
    from oletools.olevba import VBA_Parser, filter_vba  # type: ignore

    HAS_OLETOOLS = True
except ImportError:
    HAS_OLETOOLS = False

def extract_connections(xlsx_path: Path) -> list[dict[str, Any]]:
    """Return external connections / links found in the package."""
    out: list[dict[str, Any]] = []
    try:
        with zipfile.ZipFile(xlsx_path, "r") as zf:
            names = zf.namelist()
            if "xl/connections.xml" in names:
                try:
                    root = ET.fromstring(zf.read("xl/connections.xml"))
                    for conn in root:
                        out.append({"type": "connection", "id": conn.get("id"),
                                    "name": conn.get("name"), "kind": conn.get("type"),
                                    "description": conn.get("description")})
                except ET.ParseError:
                    out.append({"type": "connection", "note": "connections.xml (unparseable)"})
            for n in names:
                if n.startswith("xl/externalLinks/"):
                    out.append({"type": "external_link", "part": n})
    except Exception as exc:
        out.append({"type": "error", "error": f"{type(exc).__name__}: {exc}"})
    return out


def extract_defined_names(wb_formulas: Any) -> list[dict[str, str]]:
    out: list[dict[str, str]] = []
    try:
        for name, dn in getattr(wb_formulas.defined_names, "items", lambda: [])():
            out.append({"name": name, "value": str(getattr(dn, "value", dn))})
    except Exception:
        pass
    return out[:50]


def extract_data_validations(ws: Any) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    try:
        for dv in ws.data_validations.dataValidation:
            out.append({"type": dv.type, "formula1": dv.formula1,
                        "ranges": [str(r) for r in dv.sqref.ranges]})
    except Exception:
        pass
    return out


def extract_m_code(xlsx_path: Path) -> dict[str, Any]:
    """Extract Power Query M code (Section1.m) from an OpenXML workbook's DataMashup XML."""
    result: dict[str, Any] = {
        "has_mashup": False,
        "section1_m": None,
        "queries": [],
        "error": None,
    }
    try:
        with zipfile.ZipFile(xlsx_path, "r") as zf:
            xml_candidates = [
                name
                for name in zf.namelist()
                if name.startswith("xl/customXml/item") and name.endswith(".xml")
            ]
            mashup_b64: str | None = None
            for xml_name in xml_candidates:
                raw_xml = zf.read(xml_name)
                try:
                    root = ET.fromstring(raw_xml)
                except ET.ParseError:
                    continue
                if root.tag.endswith("DataMashup") and root.text and root.text.strip():
                    mashup_b64 = root.text.strip()
                    break

            if not mashup_b64:
                return result

            result["has_mashup"] = True
            blob = base64.b64decode(mashup_b64)
            if len(blob) < 8:
                result["error"] = "DataMashup payload shorter than 8-byte header."
                return result

            _, pkg_len = struct.unpack("<II", blob[:8])
            pkg_bytes = blob[8 : 8 + pkg_len]

            with zipfile.ZipFile(io.BytesIO(pkg_bytes), "r") as m_zip:
                target_part = next(
                    (n for n in m_zip.namelist() if n.lower().endswith("section1.m")),
                    None,
                )
                if not target_part:
                    result["error"] = "DataMashup present, but Section1.m not found."
                    return result

                m_text = m_zip.read(target_part).decode("utf-8", errors="replace").strip()
                result["section1_m"] = m_text
                query_matches = re.findall(
                    r"(?ms)^\s*(?:shared\s+)?#?\"?([A-Za-z0-9_ .-]+)\"?\s*=\s*(.*?)(?=^\s*(?:shared\s+|let\b|\Z))",
                    m_text,
                )
                queries = []
                for q_name, q_body in query_matches:
                    q_clean_name = q_name.strip()
                    if q_clean_name.lower() == "section":
                        continue
                    steps = re.findall(r"(?m)^\s*#?\"?([A-Za-z0-9_ ]+)\"?\s*=", q_body)
                    queries.append({
                        "name": q_clean_name,
                        "steps": steps[:12],
                        "lines": len(q_body.splitlines()),
                    })
                result["queries"] = queries
    except Exception as exc:
        result["error"] = f"{type(exc).__name__}: {exc}"

    return result


def extract_vba_macros(xlsx_path: Path) -> dict[str, Any]:
    """Extract VBA macro modules and procedures using oletools if installed."""
    has_bin = False
    try:
        with zipfile.ZipFile(xlsx_path, "r") as zf:
            has_bin = any(n.lower().endswith("vbaproject.bin") for n in zf.namelist())
    except Exception:
        pass

    result: dict[str, Any] = {
        "has_vba_bin": has_bin,
        "oletools_available": HAS_OLETOOLS,
        "modules": [],
        "error": None,
    }

    if not has_bin:
        return result

    if not HAS_OLETOOLS:
        result["error"] = "vbaProject.bin detected; install `oletools` to extract VBA source."
        return result

    try:
        parser = VBA_Parser(str(xlsx_path))
        if parser.detect_vba_macros():
            for _, _, vba_filename, vba_code in parser.extract_all_macros():
                clean_code = filter_vba(vba_code).strip()
                procs = re.findall(
                    r"(?mi)^\s*(?:Public\s+|Private\s+)?(?:Static\s+)?(Sub|Function|Property\s+(?:Get|Let|Set))\s+([A-Za-z0-9_]+)\s*\(([^)]*)\)",
                    clean_code,
                )
                result["modules"].append({
                    "name": vba_filename,
                    "lines": len(clean_code.splitlines()) if clean_code else 0,
                    "procedures": [
                        {"kind": kind, "name": name, "args": args.strip()}
                        for kind, name, args in procs
                    ],
                    "code": clean_code,
                })
        parser.close()
    except Exception as exc:
        result["error"] = f"{type(exc).__name__}: {exc}"

    return result


def parse_autofilter_details(af_obj: Any, headers: list[str] | None = None) -> list[str]:
    """Extract human-readable active filter column rules from an openpyxl AutoFilter object."""
    if not af_obj or not getattr(af_obj, "ref", None):
        return []

    details: list[str] = []
    filter_cols = getattr(af_obj, "filterColumn", None) or []
    for fc in filter_cols:
        col_id = getattr(fc, "colId", None)
        col_label = (
            headers[col_id]
            if (headers is not None and col_id is not None and 0 <= col_id < len(headers))
            else f"colId={col_id}"
        )
        criteria: list[str] = []
        if getattr(fc, "filters", None) and getattr(fc.filters, "filter", None):
            vals = [str(getattr(f, "val", "")) for f in fc.filters.filter]
            if vals:
                criteria.append(f"in {{{', '.join(vals[:6])}}}")
        if getattr(fc, "customFilters", None) and getattr(fc.customFilters, "customFilter", None):
            for cf in fc.customFilters.customFilter:
                op = getattr(cf, "operator", "equal")
                val = getattr(cf, "val", "")
                criteria.append(f"{op} {val}")
        if getattr(fc, "top10", None):
            t10 = fc.top10
            criteria.append(f"top10(val={getattr(t10, 'val', '')})")
        if getattr(fc, "dynamicFilter", None):
            df_flt = fc.dynamicFilter
            criteria.append(f"dynamic({getattr(df_flt, 'type', '')})")

        if criteria:
            details.append(f"`{col_label}`: {' & '.join(criteria)}")
        else:
            details.append(f"`{col_label}`: active rule")

    return details


def summarize_formula_range(
    ws_formulas: openpyxl.worksheet.worksheet.Worksheet,
    ws_values: openpyxl.worksheet.worksheet.Worksheet | None,
    min_col: int,
    min_row: int,
    max_col: int,
    max_row: int,
    max_samples: int = 6,
) -> dict[str, Any]:
    """Inspect formula strings, Excel function usage, cross-sheet links, and uncached cells."""
    if max_row < min_row or max_col < min_col:
        return {
            "formula_count": 0,
            "uncached_count": 0,
            "functions": [],
            "cross_sheet_refs": [],
            "samples": [],
        }

    formula_count = 0
    uncached_count = 0
    fn_counts: dict[str, int] = {}
    cross_sheets: list[str] = []
    samples: list[str] = []

    for r_idx in range(min_row, max_row + 1):
        for c_idx in range(min_col, max_col + 1):
            raw_val = ws_formulas.cell(row=r_idx, column=c_idx).value
            if isinstance(raw_val, str) and raw_val.startswith("="):
                formula_count += 1
                cached_val = (
                    ws_values.cell(row=r_idx, column=c_idx).value
                    if ws_values is not None
                    else None
                )
                if cached_val is None:
                    uncached_count += 1

                for fn_name in re.findall(r"\b([A-Za-z_][A-Za-z0-9_.]*)\s*\(", raw_val):
                    upper_fn = fn_name.upper()
                    fn_counts[upper_fn] = fn_counts.get(upper_fn, 0) + 1

                for ref_match in re.findall(r"(?:'([^']+)'|([A-Za-z0-9_]+))!\$?[A-Za-z]{1,3}\$?\d+", raw_val):
                    sheet_ref = ref_match[0] or ref_match[1]
                    if sheet_ref and sheet_ref not in cross_sheets:
                        cross_sheets.append(sheet_ref)

                if len(samples) < max_samples:
                    coord = f"{get_column_letter(c_idx)}{r_idx}"
                    cached_txt = repr(cached_val) if cached_val is not None else "None/Uncached"
                    samples.append(f"`{coord}`: `{raw_val}` -> {cached_txt}")

    top_fns = [
        f"{fn}({cnt})"
        for fn, cnt in sorted(fn_counts.items(), key=lambda item: (-item[1], item[0]))[:8]
    ]

    return {
        "formula_count": formula_count,
        "uncached_count": uncached_count,
        "functions": top_fns,
        "cross_sheet_refs": cross_sheets[:8],
        "samples": samples,
    }


def _format_num(val: float) -> str:
    """Compact number formatting without trailing noise."""
    if pd.isna(val):
        return "NaN"
    if float(val).is_integer():
        return f"{int(val):,}"
    return f"{val:,.3f}".rstrip("0").rstrip(".")


def summarize_dataframe(
    df: pd.DataFrame,
    max_cols: int = 30,
    z_thresh: float = 3.0,
    max_cat_set: int = 15,
) -> list[dict[str, str]]:
    """
    Generate detailed column summaries:
    - Data type (pandas dtype + semantic kind)
    - Numeric: 5-number summary (min, Q1, median, Q3, max) + Z-score outlier count & values
    - Categorical/Text: distinct set `{a, b, c}` + cardinality
    """
    summaries: list[dict[str, str]] = []

    for col in list(df.columns)[:max_cols]:
        series = df[col]
        total_rows = len(series)
        non_null = int(series.notna().sum())
        null_count = int(series.isna().sum())
        raw_dtype = str(series.dtype)

        non_na = series.dropna()
        if non_na.empty:
            sem_type = "empty"
            profile_str = "No non-null values"
            outlier_str = "—"
        elif pd.api.types.is_bool_dtype(series) or all(isinstance(v, bool) for v in non_na):
            sem_type = "boolean"
            uniq = sorted({str(v) for v in non_na})
            profile_str = f"Set ({len(uniq)}): {{{', '.join(uniq)}}}"
            outlier_str = "—"
        elif pd.api.types.is_datetime64_any_dtype(series):
            sem_type = "datetime"
            mn, mx = non_na.min(), non_na.max()
            profile_str = f"Range: `{mn}` to `{mx}`"
            outlier_str = "—"
        else:
            is_num = pd.api.types.is_numeric_dtype(series)
            num_series = pd.to_numeric(non_na, errors="coerce") if not is_num else non_na.astype(float)
            valid_ratio = (num_series.notna().sum() / len(non_na)) if len(non_na) > 0 else 0.0

            if is_num or (valid_ratio >= 0.9 and num_series.notna().sum() > 0):
                clean_num = num_series.dropna().astype(float)
                sem_type = f"numeric ({raw_dtype})"
                q0, q1, q2, q3, q4 = np.percentile(clean_num, [0, 25, 50, 75, 100])
                profile_str = (
                    f"Min: `{_format_num(q0)}` | Q1: `{_format_num(q1)}` | "
                    f"Med: `{_format_num(q2)}` | Q3: `{_format_num(q3)}` | Max: `{_format_num(q4)}`"
                )

                std = float(clean_num.std(ddof=1)) if len(clean_num) > 1 else 0.0
                if std > 0:
                    mean = float(clean_num.mean())
                    z_scores = (clean_num - mean) / std
                    outlier_mask = z_scores.abs() > z_thresh
                    outlier_vals = clean_num[outlier_mask]
                    max_abs_z = float(z_scores.abs().max())
                    if len(outlier_vals) > 0:
                        sample_out = ", ".join(_format_num(v) for v in outlier_vals.head(4).tolist())
                        suffix = "..." if len(outlier_vals) > 4 else ""
                        outlier_str = (
                            f"**{len(outlier_vals)}** (`|z|>{z_thresh:g}`, max `|z|`={max_abs_z:.2f}): "
                            f"[{sample_out}{suffix}]"
                        )
                    else:
                        outlier_str = f"0 (max `|z|`={max_abs_z:.2f})"
                else:
                    outlier_str = "0 (zero variance)"
            else:
                sem_type = f"categorical ({raw_dtype})"
                unique_vals = list(dict.fromkeys(str(v).strip() for v in non_na if str(v).strip() != ""))
                card = len(unique_vals)
                shown = unique_vals[:max_cat_set]
                ellipsis = f", ... +{card - max_cat_set} more" if card > max_cat_set else ""
                profile_str = f"Set ({card}): {{{', '.join(shown)}{ellipsis}}}"
                outlier_str = "—"

        summaries.append({
            "column": str(col),
            "dtype": sem_type,
            "non_null": f"{non_null}/{total_rows}",
            "nulls": str(null_count),
            "summary": profile_str,
            "outliers": outlier_str,
        })

    return summaries


def read_range_with_filter_awareness(
    ws: openpyxl.worksheet.worksheet.Worksheet,
    min_col: int,
    min_row: int,
    max_col: int,
    max_row: int,
    max_sample_rows: int = 500,
) -> dict[str, Any]:
    """
    Read a worksheet or Excel table range while checking row visibility (`row_dimensions[r].hidden`).
    Profiles visible rows when filters/hidden rows are active, and reports hidden row counts.
    """
    if max_row < min_row or max_col < min_col:
        return {
            "df_visible": pd.DataFrame(),
            "headers": [],
            "total_data_rows": 0,
            "visible_data_rows": 0,
            "hidden_data_rows": 0,
            "truncated": False,
        }

    header_cells = next(
        ws.iter_rows(
            min_row=min_row,
            max_row=min_row,
            min_col=min_col,
            max_col=max_col,
            values_only=True,
        ),
        (),
    )
    headers = [
        str(h).strip() if h is not None and str(h).strip() else f"col_{i}"
        for i, h in enumerate(header_cells)
    ]

    visible_rows: list[tuple[Any, ...]] = []
    total_data_rows = 0
    hidden_data_rows = 0
    truncated = False

    for r_idx in range(min_row + 1, max_row + 1):
        row_vals = next(
            ws.iter_rows(
                min_row=r_idx,
                max_row=r_idx,
                min_col=min_col,
                max_col=max_col,
                values_only=True,
            ),
            (),
        )
        if not row_vals or all(v is None or str(v).strip() == "" for v in row_vals):
            continue

        total_data_rows += 1
        row_dim = ws.row_dimensions.get(r_idx)
        is_hidden = bool(getattr(row_dim, "hidden", False))

        if is_hidden:
            hidden_data_rows += 1
            continue

        if len(visible_rows) < max_sample_rows:
            visible_rows.append(row_vals)
        else:
            truncated = True

    df_visible = (
        pd.DataFrame(visible_rows, columns=headers)
        if visible_rows
        else pd.DataFrame(columns=headers)
    )
    return {
        "df_visible": df_visible,
        "headers": headers,
        "total_data_rows": total_data_rows,
        "visible_data_rows": total_data_rows - hidden_data_rows,
        "hidden_data_rows": hidden_data_rows,
        "truncated": truncated,
    }


def inspect_workbook(xlsx_path: Path, max_sample_rows: int = 500) -> dict[str, Any]:
    """Inspect sheets, Excel tables, active filters, formulae, pandas profiles, VBA, and M."""
    info: dict[str, Any] = {
        "path": xlsx_path,
        "sheet_names": [],
        "sheets": [],
        "vba": extract_vba_macros(xlsx_path),
        "mquery": extract_m_code(xlsx_path),
        "error": None,
    }

    try:
        wb_val = openpyxl.load_workbook(xlsx_path, read_only=False, data_only=True, keep_vba=True)
        wb_frm = openpyxl.load_workbook(xlsx_path, read_only=False, data_only=False, keep_vba=True)
    except Exception as exc:
        info["error"] = f"{type(exc).__name__}: {exc}"
        return info

    info["sheet_names"] = list(wb_val.sheetnames)
    info["connections"] = extract_connections(xlsx_path)
    info["defined_names"] = extract_defined_names(wb_frm)

    for sheet_name in wb_val.sheetnames:
        ws = wb_val[sheet_name]
        ws_f = wb_frm[sheet_name] if sheet_name in wb_frm.sheetnames else None

        sheet_af = getattr(ws, "auto_filter", None)
        sheet_af_ref = getattr(sheet_af, "ref", None) if sheet_af else None

        table_profiles: list[dict[str, Any]] = []
        for tbl_name, tbl in getattr(ws, "tables", {}).items():
            tbl_obj = ws.tables[tbl_name] if isinstance(tbl, str) else tbl
            ref = getattr(tbl_obj, "ref", str(tbl_obj))
            try:
                min_c, min_r, max_c, max_r = range_boundaries(ref)
                parsed = read_range_with_filter_awareness(
                    ws, min_c, min_r, max_c, max_r, max_sample_rows=max_sample_rows
                )
                tbl_af = getattr(tbl_obj, "auto_filter", None)
                af_rules = parse_autofilter_details(tbl_af, parsed["headers"])
                has_filter = bool(
                    (tbl_af and getattr(tbl_af, "ref", None)) or parsed["hidden_data_rows"] > 0
                )
                f_info = (
                    summarize_formula_range(ws_f, ws, min_c, min_r, max_c, max_r)
                    if ws_f is not None
                    else summarize_formula_range(ws, None, min_c, min_r, max_c, max_r)
                )
                table_profiles.append({
                    "name": tbl_name,
                    "ref": ref,
                    "has_filter": has_filter,
                    "filter_rules": af_rules,
                    "total_rows": parsed["total_data_rows"],
                    "visible_rows": parsed["visible_data_rows"],
                    "hidden_rows": parsed["hidden_data_rows"],
                    "sampled_rows": len(parsed["df_visible"]),
                    "truncated": parsed["truncated"],
                    "formula_info": f_info,
                    "columns_summary": (
                        summarize_dataframe(parsed["df_visible"])
                        if not parsed["df_visible"].empty
                        else []
                    ),
                })
            except Exception as exc:
                table_profiles.append({
                    "name": tbl_name,
                    "ref": ref,
                    "error": f"{type(exc).__name__}: {exc}",
                })

        max_c = ws.max_column or 0
        max_r = ws.max_row or 0
        sheet_parsed = read_range_with_filter_awareness(
            ws, 1, 1, max_c, max_r, max_sample_rows=max_sample_rows
        )
        sheet_af_rules = parse_autofilter_details(sheet_af, sheet_parsed["headers"])
        sheet_has_filter = bool(sheet_af_ref or sheet_parsed["hidden_data_rows"] > 0)
        sheet_f_info = (
            summarize_formula_range(ws_f, ws, 1, 1, max_c, max_r)
            if ws_f is not None
            else summarize_formula_range(ws, None, 1, 1, max_c, max_r)
        )

        info["sheets"].append({
            "name": sheet_name,
            "state": ws.sheet_state,
            "data_validations": extract_data_validations(ws),
            "max_row": ws.max_row,
            "max_column": ws.max_column,
            "sheet_filter_ref": sheet_af_ref,
            "sheet_has_filter": sheet_has_filter,
            "sheet_filter_rules": sheet_af_rules,
            "total_rows": sheet_parsed["total_data_rows"],
            "visible_rows": sheet_parsed["visible_data_rows"],
            "hidden_rows": sheet_parsed["hidden_data_rows"],
            "sampled_rows": len(sheet_parsed["df_visible"]),
            "truncated": sheet_parsed["truncated"],
            "formula_info": sheet_f_info,
            "tables": table_profiles,
            "columns_summary": (
                summarize_dataframe(sheet_parsed["df_visible"])
                if not sheet_parsed["df_visible"].empty
                else []
            ),
        })

    wb_val.close()
    wb_frm.close()
    return info


def _render_column_table(cols: list[dict[str, str]], lines: list[str]) -> None:
    lines.append(
        "| Column | Data Type | Non-Null | Nulls | Statistical / Categorical Summary | Outliers (`|z| > 3`) |"
    )
    lines.append("| :--- | :--- | :---: | :---: | :--- | :--- |")
    for c in cols:
        lines.append(
            f"| `{c['column']}` | `{c['dtype']}` | {c['non_null']} | {c['nulls']} | {c['summary']} | {c['outliers']} |"
        )
    lines.append("")


def _render_formula_block(f_info: dict[str, Any], lines: list[str], indent: str = "") -> None:
    f_cnt = f_info.get("formula_count", 0)
    if not f_cnt:
        return
    uncached = f_info.get("uncached_count", 0)
    fns = ", ".join(f_info.get("functions", [])) or "none"
    refs = ", ".join(f"`{r}`" for r in f_info.get("cross_sheet_refs", [])) or "none"
    uncached_note = f" | **Uncached/Stale:** {uncached}" if uncached else ""
    lines.append(
        f"{indent}- **Formulae:** {f_cnt} cell(s){uncached_note} | **Functions:** `{fns}` | **Cross-Sheet Refs:** {refs}"
    )
    if f_info.get("samples"):
        lines.append(f"{indent}  - Sample formulae: {'; '.join(f_info['samples'])}")


def build_excel_map(root: str = ".", output_file: str = "EXCEL_MAP.md") -> None:
    root_path = Path(root).resolve()
    files = sorted(
        p
        for p in root_path.rglob("*")
        if p.is_file()
        and p.suffix.lower() in EXCEL_EXTS
        and not p.name.startswith("~$")
        and not any(part in SKIP_DIRS for part in p.relative_to(root_path).parts)
    )

    workbooks = [inspect_workbook(p) for p in files]

    lines: list[str] = [
        "# Excel Workbook Discovery Map",
        "",
        "> **Agent Instructions:** Read **Section 1 (Workbook Directory)** first to locate workbooks, sheets, tables, filters, formulae, macros, and queries. "
        "Consult **Section 2 (Sheets, Tables, Formulae & Statistical Profiles)** for column data types, 5-number summaries, Z-score outliers, categorical sets, filter states, and formulas. "
        "Inspect **Section 3 (VBA Macros & Power Query M Code)** for automation logic.",
        "",
        "---",
        "",
        "## 1. Workbook Directory (Structure First)",
        "",
        "| Workbook | Sheets | Excel Tables | Active Filters | Formula Cells | VBA Modules | Power Query Queries | Status |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |",
    ]

    for wb in workbooks:
        rel = wb["path"].relative_to(root_path).as_posix()
        if wb["error"]:
            lines.append(f"| `{rel}` | 0 | 0 | 0 | 0 | 0 | 0 | Error: {wb['error']} |")
            continue
        table_count = sum(len(s["tables"]) for s in wb["sheets"])
        filter_count = sum(
            (1 if s["sheet_has_filter"] else 0)
            + sum(1 for t in s["tables"] if t.get("has_filter"))
            for s in wb["sheets"]
        )
        formula_total = sum(s["formula_info"]["formula_count"] for s in wb["sheets"])
        vba_count = len(wb["vba"]["modules"])
        pq_count = len(wb["mquery"]["queries"])
        status_bits = []
        if wb["vba"]["has_vba_bin"]:
            status_bits.append("VBA")
        if wb["mquery"]["has_mashup"]:
            status_bits.append("MQuery")
        if formula_total:
            status_bits.append("Formulae")
        if filter_count:
            status_bits.append("Filtered")
        status = ", ".join(status_bits) if status_bits else "Data/Sheets"
        lines.append(
            f"| `{rel}` | {len(wb['sheets'])} | {table_count} | {filter_count} | {formula_total} | {vba_count} | {pq_count} | {status} |"
        )

    lines.extend([
        "",
        "---",
        "",
        "## 2. Sheets, Tables, Formulae & Statistical Profiles",
        "",
    ])

    for wb in workbooks:
        rel = wb["path"].relative_to(root_path).as_posix()
        lines.append(f"### `{rel}`")
        if wb["error"]:
            lines.append(f"- **Error:** {wb['error']}")
            lines.append("")
            continue

        for s in wb["sheets"]:
            filter_badge = "None"
            if s["sheet_has_filter"]:
                rules_txt = f" ({'; '.join(s['sheet_filter_rules'])})" if s["sheet_filter_rules"] else ""
                ref_txt = f" on `{s['sheet_filter_ref']}`" if s["sheet_filter_ref"] else ""
                filter_badge = (
                    f"**Active**{ref_txt}{rules_txt} — "
                    f"{s['visible_rows']}/{s['total_rows']} rows visible ({s['hidden_rows']} hidden)"
                )

            lines.append(
                f"#### Sheet `{s['name']}` (state: `{s['state']}`, grid: {s['max_row']}x{s['max_column']}, filter: {filter_badge})"
            )
            _render_formula_block(s["formula_info"], lines)
            if s.get("data_validations"):
                dv_str = "; ".join(
                    f"`{v['type']}` on {', '.join(v['ranges'])}"
                    for v in s["data_validations"][:10])
                lines.append(f"- **Data Validations:** {dv_str}")

            if s["tables"]:
                for t in s["tables"]:
                    if t.get("error"):
                        lines.append(f"- **Table `{t['name']}` ({t['ref']}):** Error — {t['error']}")
                        continue
                    t_filter = (
                        f"Filtered ({'; '.join(t['filter_rules'])}) — {t['visible_rows']}/{t['total_rows']} visible"
                        if t["has_filter"]
                        else f"Unfiltered ({t['total_rows']} rows)"
                    )
                    lines.append(f"**Excel Table `{t['name']}`** (`{t['ref']}` | {t_filter}):")
                    _render_formula_block(t.get("formula_info", {}), lines, indent="  ")
                    if t["columns_summary"]:
                        _render_column_table(t["columns_summary"], lines)
                    else:
                        lines.append("- *No visible data rows in table.*")
                        lines.append("")

            if not s["tables"]:
                if not s["columns_summary"]:
                    lines.append("- *No visible tabular rows detected.*")
                    lines.append("")
                else:
                    lines.append(
                        f"**Sheet Grid Summary** (profiled {s['sampled_rows']} visible rows"
                        f"{', truncated at sample limit' if s['truncated'] else ''}):"
                    )
                    _render_column_table(s["columns_summary"], lines)

    lines.extend([
        "---",
        "",
        "## 3. VBA Macros & Power Query M Code",
        "",
    ])

    for wb in workbooks:
        rel = wb["path"].relative_to(root_path).as_posix()
        lines.append(f"### `{rel}`")

        vba = wb["vba"]
        if vba["error"]:
            lines.append(f"- **VBA Note:** {vba['error']}")
        elif vba["modules"]:
            for mod in vba["modules"]:
                procs_str = (
                    ", ".join(f"{p['kind']} {p['name']}({p['args']})" for p in mod["procedures"])
                    or "no Sub/Function headers parsed"
                )
                lines.append(f"- **VBA Module `{mod['name']}`** ({mod['lines']} lines) — Procedures: `{procs_str}`")
                lines.append("```vba")
                lines.append(mod["code"])
                lines.append("```")
        else:
            lines.append("- **VBA:** None")

        mq = wb["mquery"]
        if mq["error"]:
            lines.append(f"- **Power Query Note:** {mq['error']}")
        elif mq["queries"]:
            for q in mq["queries"]:
                steps_str = " -> ".join(q["steps"]) if q["steps"] else "raw expression"
                lines.append(f"- **M Query `{q['name']}`** ({q['lines']} lines) — Steps: `{steps_str}`")
        if mq["section1_m"]:
            lines.append("- **Extracted `Section1.m`:**")
            lines.append("```powerquery")
            lines.append(mq["section1_m"])
            lines.append("```")
        elif not mq["error"]:
            lines.append("- **Power Query:** None")

        lines.append("")

    lines.extend(["---", "", "## 4. External Connections & Defined Names", ""])
    for wb in workbooks:
        if wb["error"]: continue
        rel = wb["path"].relative_to(root_path).as_posix()
        conns = wb.get("connections") or []
        dns = wb.get("defined_names") or []
        if not conns and not dns: continue
        lines.append(f"### `{rel}`")
        if conns:
            lines.append("**External connections / links:**")
            for c in conns:
                bits = [f"type=`{c.get('type')}`"]
                for k in ("name", "kind", "part", "description"):
                    if c.get(k): bits.append(f"{k}=`{c[k]}`")
                lines.append("- " + " ".join(bits))
            lines.append("")
        if dns:
            lines.append(f"**Defined names ({len(dns)}):** " +
                         ", ".join(f"`{d['name']}`" for d in dns[:20]))
            lines.append("")

    out_path = root_path / output_file
    out_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"Generated {out_path} ({len(workbooks)} workbooks indexed).")


if __name__ == "__main__":
    target_dir = sys.argv[1] if len(sys.argv) > 1 else "."
    out_name = sys.argv[2] if len(sys.argv) > 2 else "EXCEL_MAP.md"
    build_excel_map(target_dir, out_name)