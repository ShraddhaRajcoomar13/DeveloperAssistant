"""Tests for repository-map scoping and shipped configuration files."""

import json
from pathlib import Path

from repo_map import build_repo_map

BASE_DIR = Path(__file__).resolve().parent


def _read_map(root: Path) -> str:
    return (root / "REPO_MAP.md").read_text(encoding="utf-8")


def test_skips_excluded_directories_inside_the_root(tmp_path):
    (tmp_path / "build").mkdir()
    (tmp_path / "build" / "generated.py").write_text("", encoding="utf-8")
    (tmp_path / "app.py").write_text("def run():\n    pass\n", encoding="utf-8")

    build_repo_map(tmp_path)

    text = _read_map(tmp_path)
    assert "app.py" in text
    assert "build/generated.py" not in text


def test_indexes_a_root_that_sits_under_an_excluded_directory(tmp_path):
    root = tmp_path / "build" / "repo"
    root.mkdir(parents=True)
    (root / "app.py").write_text("def run():\n    pass\n", encoding="utf-8")

    build_repo_map(root)

    assert "app.py" in _read_map(root)


def test_example_reporter_config_is_valid_and_sanitised():
    example = BASE_DIR / "log_health_reporter_config.example.json"
    config = json.loads(example.read_text(encoding="utf-8"))

    assert config["email"]["to"]
    assert config["provider"] in {"openai", "gemini"}
    # Shipped examples must not contain a real mailbox.
    for field in ("to", "cc", "bcc"):
        for address in config["email"][field]:
            assert address.endswith("@example.com")


def test_helpme_points_at_the_generated_map():
    text = (BASE_DIR / "HELPME.md").read_text(encoding="utf-8")

    assert "REPO_MAP.md" in text
    assert "repo_map.py" in text
