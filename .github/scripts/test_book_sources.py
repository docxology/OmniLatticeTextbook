"""Regression tests for the book-specific standalone manuscript gate."""

import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from textbook.config import declared_appendix_paths, iter_chapters, iter_unit_intros, load_config

ROOT = Path(__file__).resolve().parents[2]
BOOK = ROOT / "docs/manuscript"


@pytest.mark.parametrize("name", ["config.yaml", "config.yaml.example"])
def test_validation_list_follows_book_order(name: str) -> None:
    config = load_config(BOOK / name)
    paths = [BOOK / item["file"] for item in config["front_matter"]["files"]]
    for intro in iter_unit_intros(config):
        paths.append(intro.path(BOOK))
        paths.extend(ch.path(BOOK) for ch in iter_chapters(config) if ch.part_id == intro.part_id)
    for category in ("labs", "questions", "reference"):
        paths.extend(declared_appendix_paths(BOOK, config, category))
    assert config["files"] == [path.relative_to(BOOK).as_posix() for path in paths]
    assert len(paths) == len(set(paths))


def test_standalone_gate_rejects_shadow_and_omission(tmp_path: Path) -> None:
    book = tmp_path / "docs/manuscript"
    shutil.copytree(BOOK, book)
    snapshot = Path("rendered/build-snapshot/figures")
    shutil.copytree(ROOT / snapshot, tmp_path / snapshot)
    cmd = [sys.executable, "-S", str(ROOT / ".github/scripts/check_manuscript.py"), "--root", str(tmp_path)]
    subprocess.run(cmd, check=True, capture_output=True)
    figure = tmp_path / snapshot / "gallery/gallery_line.png"
    missing = figure.rename(figure.with_suffix(".missing"))
    failed = subprocess.run(cmd, capture_output=True, text=True)
    assert failed.returncode == 1 and "manuscript.figure_inputs" in failed.stderr
    assert "gallery_line.png" in failed.stdout
    missing.rename(figure)
    shadow = book / "01_introduction.md"
    shadow.write_text("# Introduction", encoding="utf-8")
    failed = subprocess.run(cmd, capture_output=True, text=True)
    assert failed.returncode == 1 and "manuscript.book_layout" in failed.stderr
    shadow.unlink()
    config = book / "config.yaml"
    text = config.read_text(encoding="utf-8")
    config.write_text(text.replace("  - part_0/orientation.md\n", ""), encoding="utf-8")
    failed = subprocess.run(cmd, capture_output=True, text=True)
    assert failed.returncode == 1 and "manuscript.book_inventory" in failed.stderr


@pytest.mark.skipif(shutil.which("pandoc") is None, reason="requires Pandoc's LaTeX writer")
def test_numeric_bibliography_uses_bracketed_citations() -> None:
    """The numeric tufte style supplies citation numbers without author labels."""
    files = load_config(BOOK / "config.yaml")["files"]
    manuscript = "\n\n".join((BOOK / path).read_text(encoding="utf-8") for path in files)
    tex = subprocess.run(
        ["pandoc", "--from=markdown", "--to=latex", "--natbib"],
        input=manuscript,
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    assert r"\citep{mendez" in tex
    assert r"\citet{mendez" not in tex
