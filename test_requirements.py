"""Tests for the split dependency files (requirements.txt / lockfile)."""

import re
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

RUNTIME = {
    "openai",
    "google-genai",
    "python-dotenv",
    "chromadb",
    "requests",
    "reportlab",
    "o365",
    "pyside6",
    "scikit-learn",
    "openpyxl",
    "pandas",
    "pyodbc",
}

# Heavy packages that belong to retired experiments or unrelated tooling.
UNUSED = [
    "torch",
    "transformers",
    "accelerate",
    "peft",
    "datasets",
    "sentencepiece",
    "opencv-python-headless",
    "surya-ocr",
    "marker-pdf",
    "weasyprint",
    "pdftext",
    "python-pptx",
]


def _canon(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


def _entries(filename: str):
    """Yield (canonical name, raw specifier) for requirement lines."""
    for line in (BASE_DIR / filename).read_text(encoding="utf-8").splitlines():
        line = line.split("#", 1)[0].strip()
        if not line or line.startswith("-"):
            continue
        match = re.match(r"^([A-Za-z0-9][A-Za-z0-9._-]*)", line)
        if match:
            yield _canon(match.group(1)), line[len(match.group(0)):].strip()


def test_runtime_requirements_cover_the_direct_imports_and_are_bounded():
    entries = dict(_entries("requirements.txt"))

    assert set(entries) == RUNTIME
    for name, spec in entries.items():
        assert ">" in spec and "<" in spec, f"{name} is not range-bounded: {spec!r}"


def test_dev_requirements_extend_the_runtime_set():
    text = (BASE_DIR / "requirements-dev.txt").read_text(encoding="utf-8")
    entries = dict(_entries("requirements-dev.txt"))

    assert "-r requirements.txt" in text
    assert "pytest" in entries


def test_lockfile_pins_every_direct_dependency_with_an_exact_version():
    lock = dict(_entries("requirements.lock.txt"))

    assert RUNTIME <= set(lock)
    assert "pytest" in lock
    for name, spec in lock.items():
        assert re.fullmatch(r"==\d[^\s;]*", spec), f"{name} is not exactly pinned: {spec!r}"


def test_lockfile_excludes_retired_heavy_packages():
    text = _canon((BASE_DIR / "requirements.lock.txt").read_text(encoding="utf-8"))

    for package in UNUSED:
        assert _canon(package) + "==" not in text, f"{package} should not be locked"


def test_lockfile_and_runtime_files_do_not_reference_live_secrets():
    for filename in ("requirements.txt", "requirements-dev.txt", "requirements.lock.txt"):
        text = (BASE_DIR / filename).read_text(encoding="utf-8")
        assert "API_KEY" not in text
        assert "CLIENT_SECRET" not in text
