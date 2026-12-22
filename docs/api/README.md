# Manuscript configuration, audit, and editorial APIs

Use these interfaces to read the book structure, report manuscript readiness,
and prepare local editorial or reader artifacts. The source for the
published book's chapter order is [`docs/manuscript/config.yaml`](../manuscript/config.yaml).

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

## Editorial helpers

| Interface | Contract |
| --- | --- |
| [`textbook_paths`](../../src/textbook_paths.py) | Exposes `PROJECT`, `SRC`, `SCRIPTS_DIR`, and `MANUSCRIPT` as absolute paths derived from the checkout root. `discover_template_root(start)` checks a valid `TEMPLATE_TEXTBOOK_TEMPLATE_ROOT` override, then searches ancestors for the shared validation and rendering directories. It returns `None` when no root is found. `template_root()` starts at this checkout. `ensure_project_paths()` adds absent entries to `sys.path` or a supplied list and returns `PROJECT`. |
| [`textbook_io`](../../src/textbook_io.py) | `read_text(path)` reads UTF-8. `write_text_atomic(path, content)` creates parent directories, writes UTF-8 using a temporary file beside the destination, replaces the destination and returns its path. |
| [`textbook_logging.get_logger(name)`](../../src/textbook_logging.py) | Returns a named logger, adds a stream handler when it has none, and disables propagation. `LOG_LEVEL` values `0` through `3` select debug, info, warning, and error. Other values use info. |
| [`textbook_visuals.pad_png_to_square(path)`](../../src/textbook_visuals.py) | Pads a non-square PNG to a white square in place and returns its path. The file is left as-is when it is already square or Pillow is unavailable. A missing path is returned as supplied after conversion to `Path`. |

## Figure registry and gallery

The [producer guide](../visualization_guide.md) describes the plot and diagram
outputs. These two modules support the reader's figure metadata and the format
gallery:

| Interface | Contract |
| --- | --- |
| [`visualization.registry.collect_figure_registry_entries(manuscript_dir, figures_dir)`](../../src/visualization/registry.py) | Reads labeled PNG references in manuscript Markdown and returns metadata sorted by label. It raises `ValueError` for a missing explicit alt-text entry or conflicting labels for one filename. `write_figure_registry(...)` writes `figure_registry.json` under `figures_dir` and returns its path. |
| [`visualization.gallery`](../../src/visualization/gallery.py) | `load_specs()` reads the packaged gallery YAML by default. `build_gallery_registry(specs=None)` maps the specs to name and renderer pairs in specification order. `generate_gallery_figures(output_dir)` runs the packaged gallery registry and returns the generated PNG paths. |

See the [authoring guide](../authoring_guide.md) for chapter edits, the
[testing guide](../testing_guide.md#the-quality--progress-gates) for exact
verification commands, and the [rendering guide](../rendering.md) for
edition preparation.
