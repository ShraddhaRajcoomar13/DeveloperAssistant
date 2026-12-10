"""Tests for local project read access limits."""

import pytest

from project_access import LocalProjectAccess, ProjectAccessError


def test_reads_file_when_under_limit(tmp_path):
    (tmp_path / "app.py").write_text("print('ok')\n", encoding="utf-8")
    access = LocalProjectAccess(tmp_path)

    assert access.read_source_file("app.py", max_bytes=100) == "print('ok')\n"


def test_rejects_file_over_limit(tmp_path):
    (tmp_path / "big.py").write_text("x" * 50, encoding="utf-8")
    access = LocalProjectAccess(tmp_path)

    with pytest.raises(ProjectAccessError) as exc:
        access.read_source_file("big.py", max_bytes=10)

    assert "exceeded 10 bytes" in str(exc.value)


def test_no_limit_reads_large_file(tmp_path):
    (tmp_path / "big.py").write_text("x" * 50, encoding="utf-8")
    access = LocalProjectAccess(tmp_path)

    assert len(access.read_source_file("big.py")) == 50


def test_rejects_path_escape(tmp_path):
    access = LocalProjectAccess(tmp_path)

    with pytest.raises(ProjectAccessError):
        access.read_source_file("../outside.py")
