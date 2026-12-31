# Standalone Provenance & Publication-Prep Guide

## Provenance

This repository is a **filled fork** of
[docxology/template_textbook](https://github.com/docxology/template_textbook),
the modular book scaffold of the
[docxology/template](https://github.com/docxology/template) monorepo.

Fork history (see `git log`):

1. **Scaffold** — "Scaffold OmniLatticeTextbook from docxology/template_textbook":
   the template's engine (`src/textbook/`, `src/visualization/`, `src/mermaid/`),
   thin `scripts/`, no-mocks `tests/`, and structural contract were inherited
   unchanged in shape; the identity moved to The Infinite Octaves Omni-Lattice
   Textbook (author Daniel Ari Friedman, synthesising the corpus of Prudencio Mendez).
2. **Authoring** — "Author the Infinite Octaves Omni-Lattice textbook: 30
   chapters, tested formalisms, deterministic figures": all 30 chapters, 30 labs,
   and 30 question banks were filled against the contract; the real bibliography
   (31 `mendez2026*` citation keys) replaced the template's placeholder keys; the
   glossary grew to 44 anchors; `src/textbook/models.py` gained the
   Omni-Lattice formalisms (23 tested functions); chapter figures and the cover
   were generated deterministically; the evidence registry (`data/`) was
   populated and chunked.

The [retained build](../rendered/README.md) preserves the earlier PDF,
HTML, DOCX and EPUB together with its source and validation records. Use the
[pinned render guide](rendering.md) for a fresh build and the current gates.

## Publication identity

- Book: **The Infinite Octaves Omni-Lattice Textbook** — *A Modular Synthesis of
  the SynthOBS Engine Papers*
- Author: Daniel Ari Friedman (FractiAI) — synthesising the engine papers of
  Prudencio Mendez (SS Vibelandia · SynthOBS Autonomous Agent Program)
- Source repository: [docxology/OmniLatticeTextbook](https://github.com/docxology/OmniLatticeTextbook)
- Planned software version `2026.12.31` for book edition `0.1` (declared in
  `docs/manuscript/config.yaml`)
- **DOI: none yet** — see below.

## What is already prepared

Citation sidecars live at the project root and are filled except for
identifiers that only a deposit can mint:

- [`CITATION.cff`](../CITATION.cff) — CFF 1.2.0 metadata (author, ORCID,
  code license Apache-2.0, repository URL, title); `doi:` is **empty**.
- [`.zenodo.json`](../.zenodo.json) — Zenodo deposit metadata (creators,
  description, code license Apache-2.0, upload type); the `isVersionOf` DOI is
  **empty**.
- [`codemeta.json`](../codemeta.json) — CodeMeta 2.0 record (code license
  Apache-2.0); `identifier` is **empty**.
- `docs/manuscript/config.yaml` → `publication:` — `doi`, `version_doi`, and
  `version_record` are empty and `published_artifacts` is `{}`; the
  `zenodo_description` and keywords are already written.

These blanks are intentional: **no DOI has been minted for this fork**. Do not
fabricate or cite identifiers that do not exist; the README's publication
status is honest by construction because it is derived from these empty
fields.

## Publish a current reader

Build the current edition from its signed source commit with the
[pinned build guide](rendering.md). Place the PDF in a versioned reader
directory under `rendered/`, using the declared book version. Include
the SHA-256 checksum and record the exact textbook and Template commits,
the build epoch, and the verification results alongside the PDF.
Link the versioned PDF from the root [README](../README.md).

The [retained build](../rendered/README.md) preserves the earlier edition
under `rendered/build-snapshot/`. Keep the retained files and their links
available when publishing a current reader. The Zenodo deposit and its
identifiers are tracked separately.

## What a first deposit would do

1. **GitHub.** Push this repository to `docxology/OmniLatticeTextbook` (the
   `repository_url` / `github_repository` already declared in `config.yaml`
   and the sidecars).
2. **Zenodo.** Create a Zenodo deposit from the GitHub release (or upload the
   archive directly) using `.zenodo.json`; mint the concept DOI and the first
   version DOI.
3. **Record the identifiers** in exactly two places:
   - `config.yaml` → `publication.doi`, `publication.version_doi`,
     `publication.version_record`, and `published_artifacts` (the durable
     identifiers other tooling reads);
   - the blank DOI fields in `CITATION.cff`, `.zenodo.json`, and
     `codemeta.json`.
4. **Regenerate the publishing status** (or write it honestly by hand) so the
   README's status block reflects the deposit. Until then the README states
   "not yet deposited".
5. Optionally register additional artifacts (GitHub Pages build, OSF, and so
   on) in `published_artifacts` as they come into existence — never before.

## Validation commands

Run these local release checks from the textbook project root. The
[testing guide](testing_guide.md#running-the-suite) maps the interpreter and
lock requirements for each workflow.

```bash
uv run --locked --extra dev python -m pytest tests/ --cov=src --cov-fail-under=90
uv run --locked python scripts/audit_textbook_quality.py --require-complete
```

Use the [pinned build guide](rendering.md) to regenerate release figures with
the locked Python 3.14 textbook environment and to render and validate the
book in an isolated Template checkout.

## Standalone vs. monorepo boundary

The scaffold, native coverage run, complete-manuscript audit, and local
generators can run in a standalone checkout. See the [testing guide](testing_guide.md#running-the-suite)
for the three pytest assertions that depend on Template imports.
The monorepo provides the PDF, HTML, EPUB, and DOCX render pipeline,
manuscript hydration, inline Mermaid rendering, the evidence-registry compiler
(`output/reports/evidence_registry.json`), and cross-project validation.
