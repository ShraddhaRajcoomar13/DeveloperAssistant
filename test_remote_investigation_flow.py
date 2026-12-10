from unittest.mock import MagicMock, patch
from pathlib import Path

from project_access import MAX_REPO_MAP_BYTES, RemoteProjectAccess
from production_api_client import ProductionAPIClient, ProductionAPIError
import codebase_intelligence_agent as cbi


def _fake_api():
    api = MagicMock(spec=ProductionAPIClient)
    api.get_summary.return_value = {
        "name": "Invoice_Calculator",
        "description": "Billing",
        "entry_points": ["calculator.py:calculate_total"],
    }
    api.get_files.return_value = {
        "files": [{"path": "calculator.py", "language": "python"}]
    }
    api.get_file.return_value = {
        "content": "def calculate_total(p, q):\n    return p * q\n",
        "truncated": False,
    }
    api.get_file_text.return_value = "def calculate_total(p, q):\n    return p * q\n"
    return api


def test_remote_read_repository_map_uses_api():
    reader = RemoteProjectAccess(_fake_api(), "p1")
    text = cbi.read_repository_map(reader)
    assert "calculate_total" in text
    assert "calculator.py" in text


def test_remote_repository_map_prefers_the_project_map():
    api = _fake_api()
    api.get_files.return_value = {
        "files": [
            {"path": "REPO_MAP.md", "language": "markdown"},
            {"path": "calculator.py", "language": "python"},
        ]
    }
    api.get_file_text.return_value = "# Repository Discovery Map\n\n## 1. Module Directory\n"
    reader = RemoteProjectAccess(api, "p1")

    text = cbi.read_repository_map(reader)

    assert text.startswith("# Repository Discovery Map")
    api.get_file_text.assert_called_once_with(
        "p1", "REPO_MAP.md", max_bytes=MAX_REPO_MAP_BYTES
    )
    # summary() must not be needed when the real map is available.
    api.get_summary.assert_not_called()


def test_remote_repository_map_match_is_case_insensitive():
    api = _fake_api()
    api.get_files.return_value = {"files": [{"path": "repo_map.md"}]}
    api.get_file_text.return_value = "LOWERCASE MAP"
    reader = RemoteProjectAccess(api, "p1")

    assert cbi.read_repository_map(reader) == "LOWERCASE MAP"
    api.get_file_text.assert_called_once_with(
        "p1", "repo_map.md", max_bytes=MAX_REPO_MAP_BYTES
    )


def test_remote_repository_map_is_marked_generated_when_missing():
    api = _fake_api()
    reader = RemoteProjectAccess(api, "p1")

    text = cbi.read_repository_map(reader)

    assert "Generated Repository Map" in text
    assert "no symbol index" in text
    assert "calculator.py" in text
    api.get_file_text.assert_not_called()


def test_remote_repository_map_falls_back_when_fetch_fails():
    api = _fake_api()
    api.get_files.return_value = {
        "files": [
            {"path": "REPO_MAP.md"},
            {"path": "calculator.py", "language": "python"},
        ]
    }
    api.get_file_text.side_effect = ProductionAPIError("GET /file -> 500")
    reader = RemoteProjectAccess(api, "p1")

    text = cbi.read_repository_map(reader)

    assert "Generated Repository Map" in text
    assert "calculator.py" in text


def test_remote_read_source_file_enforces_size_limit():
    api = _fake_api()
    api.get_file_text.return_value = "x" * (cbi.MAX_SOURCE_CHARS + 10)
    reader = RemoteProjectAccess(api, "p1")
    try:
        cbi.read_source_file(reader, "calculator.py")
        assert False, "expected ValueError"
    except ValueError as e:
        assert "size limit" in str(e)


def test_remote_read_source_file_rejects_non_python():
    reader = RemoteProjectAccess(_fake_api(), "p1")
    try:
        cbi.read_source_file(reader, "README.md")
        assert False, "expected ValueError"
    except ValueError as e:
        assert "Python" in str(e)


@patch("codebase_intelligence_agent.OpenAI")
def test_investigate_codebase_accepts_remote_project(mock_openai):
    api = _fake_api()
    reader = RemoteProjectAccess(api, "p1")

    # Fake a two-turn tool-use loop: one inspect call, then a final answer.
    fake_response_1 = MagicMock()
    call = MagicMock()
    call.type = "function_call"
    call.name = "inspect_source_file"
    call.arguments = '{"file_path": "calculator.py"}'
    call.call_id = "call_1"
    fake_response_1.output = [call]
    fake_response_1.id = "resp_1"

    fake_response_2 = MagicMock()
    fake_response_2.output = []
    fake_response_2.output_text = "Investigation complete."
    fake_response_2.id = "resp_2"

    mock_openai.return_value.responses.create.side_effect = [
        fake_response_1,
        fake_response_2,
    ]

    result = cbi.investigate_codebase(
        email="Subject: bad total",
        category="App_Logic_Change",
        project={"name": "Invoice_Calculator", "access": reader},
        logs="[info] ...",
    )

    assert result["files_inspected"] == ["calculator.py"]
    assert result["status"] == "investigated"
    assert api.get_file_text.called