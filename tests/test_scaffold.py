"""CLI tests for the chapter scaffolder's config validation gate."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest
import yaml


PROJECT = Path(__file__).resolve().parent.parent
SCRIPT = PROJECT / "scripts" / "scaffold_chapter.py"


def _write_config(manuscript: Path, config: dict) -> None:
    manuscript.mkdir(parents=True, exist_ok=True)
    (manuscript / "config.yaml").write_text(yaml.safe_dump(config, sort_keys=False), encoding="utf-8")


def _run_scaffold(manuscript: Path, *extra: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), "--manuscript", str(manuscript), *extra],
        cwd=PROJECT,
        capture_output=True,
        text=True,
        timeout=120,
        check=False,
    )


@pytest.mark.parametrize("extra", [(), ("--force",)])
def test_scaffold_cli_rejects_invalid_config_without_writing(tmp_path, extra):
    manuscript = tmp_path / "docs" / "manuscript"
    outside = tmp_path / "outside.md"
    config = {
        "book": {"title": "t"},
        "units": [
            {
                "id": "part_I",
                "title": "P",
                "directory": "part_I",
                "chapters": [{"file": "../../outside.md", "title": "C"}],
            }
        ],
        "appendices": {
            "reference": [{"file": "../../outside.md"}],
            "labs": [{"unit": "../outside", "files": ["../escape.md"]}],
            "questions": [{"unit": "part_I", "files": ["../../escape.md"]}],
        },
    }
    _write_config(manuscript, config)

    result = _run_scaffold(manuscript, *extra)

    assert result.returncode != 0
    assert "invalid config" in result.stdout
    assert not outside.exists()
    assert list(manuscript.rglob("*.md")) == []


def test_scaffold_cli_writes_under_the_selected_manuscript(tmp_path):
    manuscript = tmp_path / "docs" / "manuscript"
    config = {
        "book": {"title": "t"},
        "units": [
            {
                "id": "part_I",
                "title": "P",
                "directory": "part_I",
                "chapters": [{"file": "chapter.md", "title": "Chapter"}],
            }
        ],
    }
    _write_config(manuscript, config)

    result = _run_scaffold(manuscript)

    assert result.returncode == 0, result.stdout + result.stderr
    assert (manuscript / "part_I" / "chapter.md").is_file()
    assert (manuscript / "labs" / "part_I" / "lab_chapter.md").is_file()
    assert (manuscript / "questions" / "part_I" / "q_chapter.md").is_file()