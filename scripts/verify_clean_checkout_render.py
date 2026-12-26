"""Run the pinned clean-checkout textbook render and validate its outputs.

This local release gate mirrors the recipe in docs/rendering.md: it clones the
pinned Template checkout and the current committed textbook HEAD into a
temporary workspace, renders the configured PDF/HTML/DOCX/EPUB formats, then
validates sections, tokens, figures, artifacts, and receipts with
``textbook.render_verification``. A small JSON report is written to
``rendered/verification/clean-checkout-render.json`` by default.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from _bootstrap import PROJECT as PROJECT_DIR

TEMPLATE_REPOSITORY = "https://github.com/docxology/template.git"
TEMPLATE_COMMIT = "87704feae0a4490ef7dad9c931d268e8c30273c2"
RENDERER_PYTHON = "3.14.10"
REPORT_RELATIVE = Path("rendered") / "verification" / "clean-checkout-render.json"


def _run(
    command: list[str],
    *,
    cwd: Path | None = None,
    env: dict[str, str] | None = None,
    input_text: str | None = None,
) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        command,
        cwd=cwd,
        env=env,
        input=input_text,
        text=True,
        capture_output=True,
        timeout=3600,
        check=False,
    )


def _require_success(result: subprocess.CompletedProcess[str], label: str) -> None:
    if result.returncode != 0:
        detail = (result.stdout + "\n" + result.stderr).strip()
        raise RuntimeError(f"{label} failed (exit {result.returncode}):\n{detail[-4000:]}")


def _tool_version(command: list[str], label: str) -> str:
    executable = shutil.which(command[0])
    if executable is None:
        raise RuntimeError(f"required executable not found on PATH: {command[0]}")
    result = _run([executable, *command[1:]])
    _require_success(result, f"{label} version check")
    return (result.stdout or result.stderr).strip()


def _check_prerequisites() -> dict[str, str]:
    versions = {
        "uv": _tool_version(["uv", "--version"], "uv"),
        "git": _tool_version(["git", "--version"], "git"),
        "node": _tool_version(["node", "--version"], "node"),
        "mmdc": _tool_version(["mmdc", "--version"], "mmdc"),
        "pandoc": _tool_version(["pandoc", "--version"], "pandoc"),
        "pandoc-crossref": _tool_version(["pandoc-crossref", "--version"], "pandoc-crossref"),
        "xelatex": _tool_version(["xelatex", "--version"], "xelatex"),
        "bibtex": _tool_version(["bibtex", "--version"], "bibtex"),
        "pdftotext": _tool_version(["pdftotext", "-v"], "pdftotext"),
    }
    if not versions["node"].startswith("v24."):
        raise RuntimeError(f"Node.js 24 is required, found {versions['node']}")
    mmdc_match = re.search(r"\b\d+\.\d+\.\d+\b", versions["mmdc"])
    if mmdc_match is None or mmdc_match.group(0) != "12.2.0":
        raise RuntimeError(f"Mermaid CLI 12.2.0 is required, found {versions['mmdc']}")
    if not versions["pandoc"].startswith("pandoc 3.14"):
        raise RuntimeError(f"Pandoc 3.14 is required, found {versions['pandoc'].splitlines()[0]}")
    return versions


def _render_clean_checkout(
    source_root: Path, scratch: Path, renderer_python: str
) -> tuple[Path, str, str]:
    head = _run(["git", "-C", str(source_root), "rev-parse", "HEAD"])
    _require_success(head, "resolve source commit")
    source_commit = head.stdout.strip()
    renderer = scratch / "template"
    project = renderer / "projects" / "working" / "OmniLatticeTextbook"

    result = _run(["git", "clone", TEMPLATE_REPOSITORY, str(renderer)])
    _require_success(result, "clone pinned Template")
    result = _run(["git", "-C", str(renderer), "checkout", "--detach", TEMPLATE_COMMIT])
    _require_success(result, "checkout pinned Template")
    actual_template = _run(["git", "-C", str(renderer), "rev-parse", "HEAD"])
    _require_success(actual_template, "resolve Template commit")
    if actual_template.stdout.strip() != TEMPLATE_COMMIT:
        raise RuntimeError("Template checkout did not resolve to the pinned commit")

    project.parent.mkdir(parents=True, exist_ok=True)
    result = _run(["git", "clone", str(source_root), str(project)])
    _require_success(result, "clone clean textbook checkout")
    result = _run(["git", "-C", str(project), "checkout", "--detach", source_commit])
    _require_success(result, "checkout source commit")

    (project / "output" / "figures").mkdir(parents=True, exist_ok=True)
    shutil.copytree(
        project / "rendered" / "build-snapshot" / "figures",
        project / "output" / "figures",
        dirs_exist_ok=True,
    )
    (project / "docs" / "output").symlink_to(Path("..") / "output")

    template_env = os.environ.copy()
    template_env["UV_PROJECT_ENVIRONMENT"] = str(renderer / ".venv")
    result = _run(
        ["uv", "sync", "--locked", "--python", RENDERER_PYTHON],
        cwd=renderer,
        env=template_env,
    )
    _require_success(result, "sync pinned Template environment")

    result = _run([renderer_python, "--version"], cwd=project)
    _require_success(result, "check Template Python")
    if result.stdout.strip() != f"Python {RENDERER_PYTHON}":
        raise RuntimeError(f"Template Python must be {RENDERER_PYTHON}, found {result.stdout.strip()}")

    project_env = os.environ.copy()
    project_env["PYTHONPATH"] = str(project / "src")
    result = _run(
        [
            renderer_python,
            "-",
        ],
        cwd=project,
        env=project_env,
        input_text=(
            "from pathlib import Path\n"
            "from visualization.registry import write_figure_registry\n"
            "write_figure_registry(Path('docs/manuscript'), Path('output/figures'))\n"
        ),
    )
    _require_success(result, "regenerate figure registry")
    result = _run([renderer_python, "scripts/analysis.py"], cwd=project, env=project_env)
    _require_success(result, "run analysis")

    render_env = template_env.copy()
    render_env.pop("NODE_PATH", None)
    render_env.pop("NODE_OPTIONS", None)
    for stage in (
        ["python", "scripts/pipeline/stage_03_render.py", "--skip-manuscript-hydration", "--project", "working/OmniLatticeTextbook"],
        ["python", "scripts/pipeline/stage_04_validate.py", "--project", "working/OmniLatticeTextbook"],
    ):
        result = _run(
            ["uv", "run", "--no-sync", "--python", RENDERER_PYTHON, *stage],
            cwd=renderer,
            env=render_env,
        )
        _require_success(result, f"run {stage[1]}")
    return project, source_commit, actual_template.stdout.strip()


def _parse_args(argv: list[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--source-root",
        type=Path,
        default=PROJECT_DIR,
        help="clean textbook git checkout to render (default: this project)",
    )
    parser.add_argument(
        "--report",
        type=Path,
        default=None,
        help=f"JSON report path (default: <source-root>/{REPORT_RELATIVE})",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    """Run the pinned render, validate it, archive the report, and return status."""
    args = _parse_args(argv)
    source_root = args.source_root.resolve()
    report_path = args.report.resolve() if args.report else source_root / REPORT_RELATIVE
    report: dict[str, Any] = {
        "schema_version": 1,
        "gate": "omnilattice-clean-checkout-render",
        "template_commit": TEMPLATE_COMMIT,
        "renderer_python": RENDERER_PYTHON,
        "status": "FAIL",
        "problems": [],
    }
    try:
        versions = _check_prerequisites()
        report["tool_versions"] = versions
        with tempfile.TemporaryDirectory(prefix="omnilattice-render-") as temporary:
            scratch = Path(temporary)
            project, source_commit, template_commit = _render_clean_checkout(
                source_root, scratch, str(scratch / "template" / ".venv" / "bin" / "python")
            )
            report["source_commit"] = source_commit
            report["template_commit"] = template_commit
            sys.path.insert(0, str(source_root / "src"))
            from textbook.render_verification import validate_rendered_edition

            verification = validate_rendered_edition(project)
            report.update(verification.as_dict())
            report["report_generated_at"] = datetime.now(timezone.utc).isoformat()
    except Exception as error:  # noqa: BLE001 - report every gate failure as JSON
        report["problems"] = [str(error)]
        report["status"] = "FAIL"
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0 if report.get("status") == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
