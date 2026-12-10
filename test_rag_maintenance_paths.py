"""Tests for pipeline script resolution in rag_maintenance."""

import pytest

from rag_maintenance import RAGMaintenanceManager


def test_resolves_scripts_from_rag_prep(tmp_path):
    (tmp_path / "rag_prep").mkdir()
    script = tmp_path / "rag_prep" / "ingest_doc_rag.py"
    script.write_text("", encoding="utf-8")

    manager = RAGMaintenanceManager(base_dir=tmp_path)

    assert manager._resolve_script("ingest_doc_rag.py") == script.resolve()


def test_prefers_root_script(tmp_path):
    (tmp_path / "rag_prep").mkdir()
    (tmp_path / "rag_prep" / "script.py").write_text("", encoding="utf-8")
    root_script = tmp_path / "script.py"
    root_script.write_text("", encoding="utf-8")

    manager = RAGMaintenanceManager(base_dir=tmp_path)

    assert manager._resolve_script("script.py") == root_script.resolve()


def test_missing_script_reports_both_locations(tmp_path):
    manager = RAGMaintenanceManager(base_dir=tmp_path)

    with pytest.raises(FileNotFoundError) as exc:
        manager._resolve_script("nope.py")

    assert "rag_prep" in str(exc.value)


def test_scripts_dir_can_be_disabled(tmp_path):
    (tmp_path / "rag_prep").mkdir()
    (tmp_path / "rag_prep" / "script.py").write_text("", encoding="utf-8")

    manager = RAGMaintenanceManager(base_dir=tmp_path, scripts_dir=None)

    with pytest.raises(FileNotFoundError):
        manager._resolve_script("script.py")
