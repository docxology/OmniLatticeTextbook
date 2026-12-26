"""Validate a rendered clean-checkout textbook edition against its config."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from textbook.audit import run_manuscript_audit
from textbook.config import load_config, validate_config

FORMAT_ARTIFACTS: dict[str, str] = {
    "pdf": "output/pdf/OmniLatticeTextbook_combined.pdf",
    "html": "output/web/index.html",
    "docx": "output/docx/OmniLatticeTextbook_combined.docx",
    "epub": "output/epub/OmniLatticeTextbook_combined.epub",
}
TOKEN_PATTERN = re.compile(r"\{\{[^{}]+\}\}|<<[A-Z][A-Z0-9_]+>>")
NON_PUBLISHED_GUIDES = frozenset({"AGENTS.md", "README.md", "SYNTAX.md"})


@dataclass(frozen=True)
class RenderVerification:
    """Structured result of validating one rendered textbook project."""

    checks: dict[str, bool]
    problems: tuple[str, ...]
    formats: tuple[str, ...]
    sections: int
    figures: int

    @property
    def passed(self) -> bool:
        """Return ``True`` when no validation problem was recorded."""
        return not self.problems

    def as_dict(self) -> dict[str, Any]:
        """Return a JSON-serializable verification summary."""
        return {
            "status": "PASS" if self.passed else "FAIL",
            "checks": self.checks,
            "formats": list(self.formats),
            "sections": self.sections,
            "figures": self.figures,
            "problems": list(self.problems),
        }


def _load_json_object(path: Path, *, label: str, problems: list[str]) -> dict[str, Any] | None:
    if not path.is_file() or path.stat().st_size == 0:
        problems.append(f"missing or empty {label}: {path.name}")
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        problems.append(f"invalid JSON in {label}: {error}")
        return None
    if not isinstance(data, dict):
        problems.append(f"{label} must be a JSON object")
        return None
    return data


def _validate_formats(
    project_dir: Path, config: dict[str, Any]
) -> tuple[tuple[str, ...], dict[str, bool], list[str]]:
    problems: list[str] = []
    checks: dict[str, bool] = {}
    render = config.get("render")
    formats_config = render.get("formats") if isinstance(render, dict) else None
    if not isinstance(formats_config, dict):
        problems.append("render.formats must be a mapping")
        return (), {"render_formats": False}, problems
    enabled = tuple(
        str(name) for name, value in formats_config.items() if value is True
    )
    if not enabled:
        problems.append("no render formats are enabled in config.yaml")
        return (), {"render_formats": False}, problems
    for name in enabled:
        key = f"format_{name}"
        if name in FORMAT_ARTIFACTS:
            artifact = project_dir / FORMAT_ARTIFACTS[name]
            ok = artifact.is_file() and artifact.stat().st_size > 0
            checks[key] = ok
            if not ok:
                problems.append(f"missing or empty {name} artifact: {FORMAT_ARTIFACTS[name]}")
        elif name == "slides":
            slide_files = [
                path
                for path in sorted((project_dir / "output" / "slides").glob("*"))
                if path.is_file() and path.stat().st_size > 0
            ] if (project_dir / "output" / "slides").is_dir() else []
            ok = bool(slide_files)
            checks[key] = ok
            if not ok:
                problems.append("slides format is enabled but no non-empty output/slides files exist")
        else:
            checks[key] = False
            problems.append(f"unsupported enabled render format: {name}")
    return enabled, checks, problems


def _validate_sources(project_dir: Path, config: dict[str, Any]) -> tuple[int, list[str]]:
    config_issues = validate_config(config)
    audit = run_manuscript_audit(
        project_dir, config, require_present=True, require_complete=True
    )
    problems = [f"config: {issue}" for issue in config_issues]
    problems.extend(audit.problems)
    return len(audit.rows), problems


def _validate_tokens(project_dir: Path) -> list[str]:
    manuscript = project_dir / "docs" / "manuscript"
    problems: list[str] = []
    for markdown in sorted(manuscript.rglob("*.md")):
        if markdown.name in NON_PUBLISHED_GUIDES:
            continue
        text = markdown.read_text(encoding="utf-8", errors="replace")
        if TOKEN_PATTERN.search(text):
            relative = markdown.relative_to(project_dir).as_posix()
            problems.append(f"unresolved placeholder token in {relative}")
    return problems


def _validate_figures(project_dir: Path) -> tuple[int, list[str]]:
    figures_dir = project_dir / "output" / "figures"
    registry_path = figures_dir / "figure_registry.json"
    problems: list[str] = []
    registry = _load_json_object(registry_path, label="figure registry", problems=problems)
    if registry is None:
        return 0, problems
    entries = registry.get("figures")
    if not isinstance(entries, list) or not entries:
        problems.append("figure registry contains no figures")
        return 0, problems
    figures_root = figures_dir.resolve()
    count = 0
    for index, entry in enumerate(entries):
        if not isinstance(entry, dict) or not isinstance(entry.get("filename"), str):
            problems.append(f"figure registry entry {index} lacks a filename")
            continue
        count += 1
        filename = entry["filename"]
        figure = (figures_dir / filename).resolve()
        if not figure.is_relative_to(figures_root) or not figure.is_file() or figure.stat().st_size == 0:
            problems.append(f"missing or unsafe figure asset: {filename}")
        source = entry.get("source_markdown")
        if isinstance(source, str) and not (project_dir / "docs" / "manuscript" / source).is_file():
            problems.append(f"figure registry source markdown missing: {source}")
    return count, problems


def _validate_render_reports(project_dir: Path) -> tuple[dict[str, bool], list[str]]:
    checks: dict[str, bool] = {}
    problems: list[str] = []
    reports = project_dir / "output" / "reports"

    provenance = _load_json_object(
        reports / "rendered_provenance.json", label="rendered provenance", problems=problems
    )
    provenance_ok = bool(
        provenance
        and provenance.get("schema_version")
        and provenance.get("consumed_manuscript")
    )
    checks["rendered_provenance"] = provenance_ok
    if provenance is not None and not provenance_ok:
        problems.append("rendered provenance lacks schema_version or consumed_manuscript entries")

    validation = _load_json_object(
        reports / "validation_report.json", label="validation report", problems=problems
    )
    validation_ok = False
    if validation is not None:
        summary = validation.get("summary")
        validation_checks = validation.get("checks")
        validation_ok = bool(
            isinstance(summary, dict)
            and summary.get("all_passed") is True
            and summary.get("failed") == 0
            and summary.get("figure_issues_count") == 0
            and isinstance(validation_checks, dict)
            and validation_checks
            and all(value is True for value in validation_checks.values())
        )
        if not validation_ok:
            problems.append("validation report does not record all checks passing")
    checks["validation_report"] = validation_ok
    return checks, problems


def validate_rendered_edition(project_dir: Path) -> RenderVerification:
    """Validate a rendered project's sources, formats, figures, and receipts."""
    project_dir = project_dir.resolve()
    config = load_config(project_dir / "docs" / "manuscript")
    problems: list[str] = []
    checks: dict[str, bool] = {}

    sections, source_problems = _validate_sources(project_dir, config)
    checks["configuration"] = not any(problem.startswith("config:") for problem in source_problems)
    checks["sections_and_stubs"] = not any(not problem.startswith("config:") for problem in source_problems)
    problems.extend(source_problems)

    token_problems = _validate_tokens(project_dir)
    checks["tokens"] = not token_problems
    problems.extend(token_problems)

    figures, figure_problems = _validate_figures(project_dir)
    checks["figures"] = not figure_problems
    problems.extend(figure_problems)

    formats, format_checks, format_problems = _validate_formats(project_dir, config)
    checks.update(format_checks)
    problems.extend(format_problems)

    report_checks, report_problems = _validate_render_reports(project_dir)
    checks.update(report_checks)
    problems.extend(report_problems)

    return RenderVerification(
        checks=checks,
        problems=tuple(problems),
        formats=formats,
        sections=sections,
        figures=figures,
    )
