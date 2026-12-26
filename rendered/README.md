# Retained textbook build

These are the build files tracked at revision
[`b33d863`](https://github.com/docxology/OmniLatticeTextbook/tree/b33d863059f1cd9898b0bdb4ea42f9738119fc44/output).
The migration preserves their bytes and directory relationships.

- [Combined PDF](build-snapshot/pdf/OmniLatticeTextbook_combined.pdf)
- [Combined HTML](build-snapshot/web/index.html)
- [Word](build-snapshot/docx/OmniLatticeTextbook_combined.docx)
- [EPUB](build-snapshot/epub/OmniLatticeTextbook_combined.epub)
- [Earlier validation](build-snapshot/reports/validation_report.json)

The [manuscript](../docs/manuscript/README.md) and
[pinned build guide](../docs/rendering.md) explain how to produce a fresh local
edition. New builds write under the ignored root-level `output/` directory.

The retained snapshot keeps the compiled PDF, HTML, Word, EPUB, figures, and
validation reports. Generated hydrated manuscript copies and intermediate
`_combined_manuscript.md` inputs were pruned so every retained Markdown link
resolves from this repository; the canonical sources remain under
[`docs/manuscript`](../docs/manuscript/README.md).
- [Clean-checkout verification](verification/README.md)
