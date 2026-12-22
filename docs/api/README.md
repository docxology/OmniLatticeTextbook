# Manuscript configuration and audit API

Use these interfaces when a tool needs to read the book structure or
report manuscript readiness. The source for the published book's chapter
order is [`docs/manuscript/config.yaml`](../manuscript/config.yaml).

| Interface | Contract |
| --- | --- |
| [`textbook.config.load_config(path)`](../../src/textbook/config.py) | Reads a YAML mapping. Pass the YAML file or its containing directory. A missing file raises `FileNotFoundError`, and a non-mapping root raises `ValueError`. Structural validation is a separate call. |
| [`textbook.config.validate_config(config)`](../../src/textbook/config.py) | Returns a list of structural issues. An empty list indicates that the checked configuration structure passed. |
| [`textbook.config.iter_chapters(config)`](../../src/textbook/config.py) | Returns chapter references in declared order. Disabled chapters are skipped by default. Use `include_disabled=True` to inventory them. An explicit `units` key takes precedence over the legacy `parts` key. |
| [`textbook.toc.build_toc(config)`](../../src/textbook/toc.py) | Returns enabled chapters numbered across the whole book from one. `chapter_number(config, part_id, file)` raises `KeyError` when the specified chapter is absent from that list. |
| [`textbook.audit.run_manuscript_audit(project_dir, config)`](../../src/textbook/audit.py) | Reads the manuscript under `project_dir/docs/manuscript` and returns an `AuditReport` with problems, per-section rows, word count, and stub count. Inspect `report.problems` for the verdict. |

Use the [quality audit script](../../scripts/audit_textbook_quality.py) for
a shell gate. The default mode requires the checked files and permits stub
markers. `--lenient` tolerates missing declared files while keeping structure
and orphan checks. `--require-complete` requires the checked files to exist
and rejects stubs in audited unit introductions, enabled chapters, and their
companion labs and questions. Those two flags are mutually exclusive. Add `--check-generated` to
check the generated Mermaid inventory under `output/figures/mermaid`.
The script exits with status 1 when the audit reports a problem and 0 when
it passes.

See the [authoring guide](../authoring_guide.md) for chapter edits, the
[testing guide](../testing_guide.md#the-quality--progress-gates) for exact
verification commands, and the [rendering guide](../rendering.md) for
edition preparation.
