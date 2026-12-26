# Testing Guide

The test suite exercises the computational backbone and manuscript structure.
The local release checks also measure code coverage and audit the filled manuscript.

## Running the suite

Run native checks from the textbook project directory. The package declares
Python `>=3.11` in [`pyproject.toml`](../pyproject.toml).
The development default in [`.python-version`](../.python-version)
is 3.15.

| Workflow | Python and dependencies | Command or procedure |
| --- | --- | --- |
| Local authoring and release verification | Textbook checkout, Python 3.15 by default, project lock and `dev` extra for pytest and pytest-cov | Use the locked native commands below and the complete-manuscript audit. |
| Hosted [CI workflow](../.github/workflows/ci.yml) | Textbook checkout, implicit uv interpreter selection and the `dev` extra | `uv run --no-progress --extra dev python -m pytest tests/ --cov=src --cov-fail-under=90`. The complete-manuscript audit remains a local release step. |
| Recompute figures for a retained build | Separate textbook environment on CPython 3.14.10 with the project lock and `visuals` extra | Follow the [figure recomputation procedure](rendering.md#recompute-figures-and-check-the-model-examples) for the package version checks. |
| Build and validate a reader | Pinned Template checkout and its locked CPython 3.14.10 environment | Follow the [rendering guide](rendering.md) to stage assets and run stages 03 and 04. |
| Clean-checkout render verification gate | Pinned Template toolchain (Pandoc 3.14, XeLaTeX, Node.js 24, Mermaid CLI 12.2.0) plus uv | Run `uv run --locked python scripts/verify_clean_checkout_render.py`; see [clean-checkout verification](../rendered/verification/README.md). |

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

In a standalone checkout, pytest skips the shared config schema test if
the Template validator is unavailable. The gallery EPUB and placeholder
image diagnostic tests also skip if their Template imports are unavailable.
Use a Template-enabled checkout with those imports for those assertions.
The pinned reader stages validate the built edition separately.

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
- `test_all_chapters_exist_and_validate` — every enabled chapter file exists and
  satisfies `validate_chapter`, including the required headings and tokens.
- `test_every_chapter_has_lab_and_questions` — each enabled chapter has its matching
  `lab_<stem>.md` and `q_<stem>.md`.
- `test_references_define_every_contract_key` — `references.bib` defines every key
  in `CITATION_KEYS` (the 31 `mendez2026*` corpus keys).
- `test_glossary_defines_every_contract_anchor` — `glossary.md` defines every
  anchor in `GLOSSARY_ANCHORS` (44 anchors).
- `test_chapters_only_cite_defined_keys` — checks the keys captured by
  `@([A-Za-z][\w]+\d{4}\w+)` in enabled chapters against the bibliography.
- `test_chapters_only_link_defined_glossary_anchors` — checks inline
  `(#gl:anchor)` targets in enabled chapters against `GLOSSARY_ANCHORS`.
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
