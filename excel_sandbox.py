"""Unconnected-Excel isolation for the isolated workspace."""
from __future__ import annotations
import re, shutil, zipfile
from pathlib import Path
import xml.etree.ElementTree as ET

def _b(root): return ET.tostring(root, encoding="utf-8", xml_declaration=True)

def _strip_workbook_xml(raw):
    try: root = ET.fromstring(raw)
    except ET.ParseError: return raw
    for parent in root.iter():
        for child in list(parent):
            if child.tag.endswith("}externalReferences"): parent.remove(child)
    return _b(root)

def _strip_workbook_rels(raw):
    try: root = ET.fromstring(raw)
    except ET.ParseError: return raw
    for rel in list(root):
        if rel.get("Type", "").endswith(("/externalLink", "/connections", "/queryTable")):
            root.remove(rel)
    return _b(root)

def _strip_content_types(raw):
    try: root = ET.fromstring(raw)
    except ET.ParseError: return raw
    for ov in list(root):
        pn = ov.get("PartName", "")
        if pn == "/xl/connections.xml" or pn.startswith(("/xl/externalLinks/", "/xl/queryTables/")):
            root.remove(ov)
    return _b(root)

def _disable_pivot_refresh(raw):
    try: root = ET.fromstring(raw)
    except ET.ParseError: return raw
    root.set("refreshOnLoad", "0")
    for child in list(root):
        if child.tag.endswith("}cacheSource"):
            for sub in list(child):
                if sub.tag.endswith(("}externalReference", "}consolidation")):
                    child.remove(sub)
    return _b(root)

def strip_external_connections(xlsx_path: Path) -> Path:
    xlsx_path = Path(xlsx_path)
    tmp = xlsx_path.with_suffix(xlsx_path.suffix + ".stripping")
    with zipfile.ZipFile(xlsx_path, "r") as src, \
         zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as dst:
        drop = set()
        for name in src.namelist():
            low = name.lower()
            if low.startswith(("xl/externallinks/", "xl/querytables/")) or low == "xl/connections.xml":
                drop.add(name)
        for name in src.namelist():
            if name in drop: continue
            data = src.read(name)
            low = name.lower()
            if low == "xl/workbook.xml": data = _strip_workbook_xml(data)
            elif low == "xl/_rels/workbook.xml.rels": data = _strip_workbook_rels(data)
            elif low == "[content_types].xml": data = _strip_content_types(data)
            elif re.match(r"xl/pivotcache/pivotcachedefinition\d+\.xml$", low):
                data = _disable_pivot_refresh(data)
            dst.writestr(name, data)
    tmp.replace(xlsx_path)
    return xlsx_path

def verify_unconnected(xlsx_path: Path) -> tuple[bool, list[str]]:
    issues = []
    with zipfile.ZipFile(xlsx_path, "r") as zf:
        names = [n.lower() for n in zf.namelist()]
    if any(n.startswith("xl/externallinks/") for n in names): issues.append("xl/externalLinks/ present")
    if "xl/connections.xml" in names: issues.append("xl/connections.xml present")
    if any(n.startswith("xl/querytables/") for n in names): issues.append("xl/queryTables/ present")
    return (not issues, issues)

def create_unconnected_copy(src: Path, dst: Path) -> Path:
    dst = Path(dst); dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)
    strip_external_connections(dst)
    ok, issues = verify_unconnected(dst)
    if not ok: raise RuntimeError(f"Unconnected copy verification failed: {issues}")
    return dst
