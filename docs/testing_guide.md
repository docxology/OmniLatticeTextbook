# Testing Guide

The test suite exercises the computational backbone and manuscript structure.
The local release checks also measure code coverage and audit the filled manuscript.

## Running the suite

Run the native checks from the project directory. The
[`.python-version`](../.python-version) file selects Python 3.15, and
the `dev` extra supplies pytest and pytest-cov. Use `--locked` for
local release verification. The separate [rendering environment](rendering.md)
uses the pinned Template checkout and Python 3.14.10.

The hosted [CI workflow](../.github/workflows/ci.yml) runs
`uv run --no-progress --extra dev pytest -q`. The coverage and
filled-manuscript commands below are local release gates.

```bash
# Full suite
uv run --locked --extra dev python -m pytest

# A single file
uv run --locked --extra dev python -m pytest tests/test_manuscript_integrity.py

# A single test
uv run --locked --extra dev python -m pytest tests/test_analysis.py::test_octave_term_supports_both_notation_conventions -v

# With coverage (the gate)
uv run --locked --extra dev python -m pytest tests/ --cov=src --cov-report=term-missing
```

`pythonpath = ["src"]`, `testpaths`, and the default options live in
[`pyproject.toml`](../pyproject.toml).

## What is tested

| File | Covers |
| --- | --- |
| [`test_config.py`](../tests/test_config.py) | `load_config`, `iter_chapters`, `validate_config`, `ChapterRef`. |
| [`test_toc.py`](../tests/test_toc.py) | TOC building, chapter numbering, section/lab/question labels. |
| [`test_content.py`](../tests/test_content.py) | `scaffold_chapter`/`scaffold_lab`/`scaffold_question_bank`, `validate_chapter`, stub/word counts. |
| [`test_models.py`](../tests/test_models.py) | The generic backbone formalisms (logistic growth, saturating response, decay, half-life, linear fit, stats, normalization). |
| [`test_analysis.py`](../tests/test_analysis.py) | `textbook.analysis.build_worked_model_summary` plus the Omni-Lattice formalism tests (`octave_term` both conventions, `catalog_size`, `prime_parity_partition`, `holographic_rhyme_field`, `metrological_overlap`, …). |
| [`test_audit.py`](../tests/test_audit.py) | `textbook.audit.run_manuscript_audit` (structural gate, `--require-complete` CLI). |
| [`test_audit_extra.py`](../tests/test_audit_extra.py) | Negative controls for the audit gate: orphan part markdown, missing appendices, incomplete companions under `--require-complete`. |
| [`test_contracts.py`](../tests/test_contracts.py) | Config-shape parity vs. `config.yaml.example`, numeric-facts registry, diagram inventory, deterministic cover art. |
| [`test_gallery.py`](../tests/test_gallery.py) | Format-gallery specs loading and deterministic rendering. |
| [`test_visualization.py`](../tests/test_visualization.py) | Deterministic figure generation and the `<part_id>_<stem>.png` filename contract. |
| [`test_mermaid.py`](../tests/test_mermaid.py) | Spec loading, source building, PNG/`.mmd` fallback. |
| [`test_paths_io.py`](../tests/test_paths_io.py) | Path resolution and atomic file I/O helpers. |
| [`test_manuscript_integrity.py`](../tests/test_manuscript_integrity.py) | The manuscript matches the contract (see below). |

## No-mocks policy

Exercise real functions and files in tests. Use temporary project trees,
numeric inputs, and generated figures for isolated, repeatable cases.

## Coverage gate

Project code targets **90% coverage** (`fail_under = 90` in
[`pyproject.toml`](../pyproject.toml), `source = ["src"]`). Use the
coverage report from the candidate revision to measure the result.

```bash
uv run --locked --extra dev python -m pytest tests/ --cov=src --cov-fail-under=90
```

## Manuscript-integrity tests

[`tests/test_manuscript_integrity.py`](../tests/test_manuscript_integrity.py)
turns the authoring contract into executable assertions against the live
manuscript:

- `test_config_is_valid` — `config.yaml` passes `validate_config`.
- `test_all_chapters_exist_and_validate` — every declared chapter file exists and
  satisfies `validate_chapter` (all required headings + tokens present).
- `test_every_chapter_has_lab_and_questions` — each chapter has its matching
  `lab_<stem>.md` and `q_<stem>.md`.
- `test_references_define_every_contract_key` — `references.bib` defines every key
  in `CITATION_KEYS` (the 31 `mendez2026*` corpus keys).
- `test_glossary_defines_every_contract_anchor` — `glossary.md` defines every
  anchor in `GLOSSARY_ANCHORS` (44 anchors).
- `test_chapters_only_cite_defined_keys` — no chapter cites an undefined `[@key]`.
- `test_chapters_only_link_defined_glossary_anchors` — no chapter links an
  undefined `#gl:` anchor.
- Figure-path checks exercise the configured paths. Use the
  [rendering guide](rendering.md) to stage and validate the retained figures
  for a reader build.

These checks run with the rest of the suite. Run the
[manuscript audit](api/README.md) for the separate progress report and
stub-count check.

## The quality / progress gates

[`scripts/audit_textbook_quality.py`](../scripts/audit_textbook_quality.py) is a
local release gate. It validates the config, audits enabled chapters, checks
companion files and prints per-section stub and word counts.

Config validation gives an explicit `units` key precedence over `parts` and
reports invalid or duplicate chapter and unit-introduction paths. The default
audit checks structure and allows stub markers.
`--require-complete` requires the checked files and rejects stubs in the
audited sections.

```bash
uv run --locked python scripts/audit_textbook_quality.py
uv run --locked python scripts/audit_textbook_quality.py --require-complete
```

Strict by default; pass `--lenient` only for partial-tree progress checks. Together with
the integrity tests this is how you grow the book past 30 chapters and stay
confident the contract is still green — see the
[authoring guide](authoring_guide.md).
