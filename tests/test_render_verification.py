"""Tests for the clean-checkout render verification contract."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

from textbook.render_verification import validate_rendered_edition

PROJECT = Path(__file__).resolve().parent.parent


def _fixture(tmp_path: Path, *, with_outputs: bool = True) -> Path:
    shutil.copytree(PROJECT / "docs" / "manuscript", tmp_path / "docs" / "manuscript")
    if with_outputs:
        for relative in (
            "output/pdf/OmniLatticeTextbook_combined.pdf",
            "output/web/index.html",
            "output/docx/OmniLatticeTextbook_combined.docx",
            "output/epub/OmniLatticeTextbook_combined.epub",
        ):
            path = tmp_path / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(b"rendered artifact")
        figures = tmp_path / "output" / "figures"
        figures.mkdir(parents=True, exist_ok=True)
        (figures / "sample.png").write_bytes(b"png")
        (figures / "figure_registry.json").write_text(
            json.dumps(
                {
                    "schema_version": 1,
                    "figures": [
                        {
                            "label": "fig:sample",
                            "filename": "sample.png",
                            "source_markdown": "part_0/orientation.md",
                        }
                    ],
                }
            ),
            encoding="utf-8",
        )
        reports = tmp_path / "output" / "reports"
        reports.mkdir(parents=True, exist_ok=True)
        (reports / "rendered_provenance.json").write_text(
            json.dumps({"schema_version": 1, "consumed_manuscript": [{"source_path": "docs/manuscript/front_matter.md"}]}),
            encoding="utf-8",
        )
        (reports / "validation_report.json").write_text(
            json.dumps(
                {
                    "checks": {"Enabled render outputs": True},
                    "summary": {"all_passed": True, "failed": 0, "figure_issues_count": 0},
                }
            ),
            encoding="utf-8",
        )
    return tmp_path


def test_rendered_edition_fixture_passes() -> None:
    import tempfile

    with tempfile.TemporaryDirectory() as temporary:
        root = _fixture(Path(temporary))
        report = validate_rendered_edition(root)
    assert report.passed, report.problems
    assert report.formats == ("pdf", "html", "epub", "docx")
    assert report.sections > 0
    assert report.figures == 1
    assert report.checks["format_pdf"] is True
    assert report.checks["rendered_provenance"] is True


def test_missing_format_artifact_and_bad_validation_report_fail(tmp_path: Path) -> None:
    root = _fixture(tmp_path)
    (root / "output" / "pdf" / "OmniLatticeTextbook_combined.pdf").unlink()
    report_path = root / "output" / "reports" / "validation_report.json"
    report_path.write_text(json.dumps({"summary": {"all_passed": False}}), encoding="utf-8")
    report = validate_rendered_edition(root)
    assert not report.passed
    assert report.checks["format_pdf"] is False
    assert report.checks["validation_report"] is False
    assert any("missing or empty pdf artifact" in problem for problem in report.problems)


def test_unresolved_token_and_missing_figure_asset_fail(tmp_path: Path) -> None:
    root = _fixture(tmp_path)
    chapter = root / "docs" / "manuscript" / "part_0" / "orientation.md"
    chapter.write_text(chapter.read_text(encoding="utf-8") + "\n{{UNRESOLVED}}\n", encoding="utf-8")
    (root / "output" / "figures" / "sample.png").unlink()
    report = validate_rendered_edition(root)
    assert report.checks["tokens"] is False
    assert report.checks["figures"] is False
    assert any("unresolved placeholder token" in problem for problem in report.problems)
    assert any("missing or unsafe figure asset" in problem for problem in report.problems)


def test_missing_outputs_and_registry_fail(tmp_path: Path) -> None:
    root = _fixture(tmp_path, with_outputs=False)
    report = validate_rendered_edition(root)
    assert not report.passed
    assert report.checks["format_pdf"] is False
    assert report.checks["figures"] is False
    assert report.checks["rendered_provenance"] is False
