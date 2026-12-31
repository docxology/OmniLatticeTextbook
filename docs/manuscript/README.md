# Manuscript Directory

This directory holds the authored textbook. The pinned renderer builds
PDF, HTML, DOCX, and EPUB from the structure in [config.yaml](config.yaml).

## Check the reading order

The renderer follows front matter, unit introductions and chapters, labs,
question banks, and reference appendices. Keep the top-level `files`
list in both configurations in that order when editing the book.
The manuscript check reads that list without installing the renderer.
Numbered Markdown at the top level switches Template to paper discovery
and can omit the nested chapters.

## Browse the chapter parts and labs

| Part | Companion exercises |
| --- | --- |
| [Part 0 · Orientation and Methods](part_0/README.md) | [Reading the register](labs/part_0/README.md) |
| [Part I · Foundations](part_I/README.md) | [Arithmetic and equilibrium](labs/part_I/README.md) |
| [Part II · Core Systems](part_II/README.md) | [Comparing worked models](labs/part_II/README.md) |
| [Part III · Implementations and Frontiers](part_III/README.md) | [Fixtures and evidence](labs/part_III/README.md) |

Start from the [lab index](labs/README.md) for the exercise structure and the
[question-bank index](questions/README.md) for practice. Use the [authoring guide](../authoring_guide.md)
and the scoped contributor guides when you change a chapter or exercise.

## Layout

```
manuscript/
├── config.yaml          # THE single source of truth: parts, chapters, front
│                        #   matter, appendices, labs, question banks, layout,
│                        #   typography, numbering. Edit this to grow the book.
├── front_matter.md      # Title, "About This Book", edition/licence, navigation
├── preface.md           # Preface (purpose, audience, how to use the book)
├── preamble.md          # LaTeX preamble (packages, margins) — fenced ```latex
├── references.bib       # BibTeX database; every [@key] must resolve here
├── glossary.md          # Master glossary; anchors {#gl:...} for [**term**] links
├── part_0/              # Orientation and Methods        (5 chapters)
├── part_I/              # Foundations: Constants, Primes, and Rhyme (6 chapters)
├── part_II/             # Core Systems: The Physical Engine Shelf (8 chapters)
├── part_III/            # Implementations, Companions, and Frontiers (11 chapters)
├── labs/                # One guided lab per chapter, grouped by part
│   ├── part_0/  part_I/  part_II/  part_III/
├── questions/           # One question bank per chapter, grouped by part
│   ├── part_0/  part_I/  part_II/  part_III/
├── appendices/          # Appendices A–E and G: authoring guide, notation, math
│                        #   review, formalism table, format gallery, index
│                        #   (Appendix F, the master glossary, is glossary.md)
└── assets/              # Cover image and other static assets
```

Each chapter file lives under `part_<label>/<stem>.md`. Its companion lab is
`labs/<part>/lab_<stem>.md` and its companion question bank is
`questions/<part>/q_<stem>.md`. These names are not arbitrary — they are derived
from `config.yaml`, and `scripts/scaffold_chapter.py` will materialise any
missing file in exactly the right shape.

## How `config.yaml` Controls Everything

| You change in `config.yaml`… | …and this updates automatically |
| --- | --- |
| `units:` (add/remove a chapter) | Table of contents, chapter numbers, integrity tests |
| `appendices.labs` / `.questions` | Which labs and banks are included and titled |
| `front_matter.files` | Front-matter order and titles |
| `rendering.number_*` | Whether chapters/figures/equations/tables are numbered |
| `layout` / `typography` | Page geometry, fonts, link colour |

You never hand-number anything. Figures, tables, equations, sections, labs, and
question banks are referenced by **label** (e.g. `[@fig:part_0_orientation]`) and
numbered at render time by `pandoc-crossref`. See [`SYNTAX.md`](SYNTAX.md).

## Render the book

Follow the [pinned render guide](../rendering.md) to build the declared front
matter, units, chapters, appendices, labs and question banks from a clean
checkout. The [retained edition](../../rendered/README.md) records the
earlier build. The [manuscript status](../manuscript_status.md) records
content and evidence scope.

The documented renderer pin displays all 36 inline Mermaid diagrams in PDF.
Its HTML reader displays the Mermaid source blocks, and the DOCX and EPUB
readers omit those inline diagrams. The [verified compatibility replay](https://github.com/docxology/OmniLatticeTextbook/issues/10#issuecomment-7380379455)
shows all 36 in each reader on a signed compatible Template revision. The
[Template release gate](https://github.com/docxology/template/issues/373) tracks the reader support needed for
the canonical recipe.

## Validating as You Write

```bash
# Structural contract + stub accounting
uv run python scripts/audit_textbook_quality.py --require-complete

# Manuscript-integrity tests (headings, labels, citations, glossary anchors)
uv run --extra dev python -m pytest tests/test_manuscript_integrity.py -v

# Full suite (engine, visuals, diagrams, structure)
uv run --extra dev python -m pytest tests/ -v
```

For the full editing contract see [`AGENTS.md`](AGENTS.md); for the authoring
walkthrough see [`appendices/appendix_authoring_guide.md`](appendices/appendix_authoring_guide.md).
