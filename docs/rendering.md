# Build and verify the textbook

The [manuscript configuration](manuscript/config.yaml) declares the front
matter, part and chapter order, labs, question banks, glossary and appendices.
The pinned renderer reads that configuration and its companion files. The
[retained build](../rendered/README.md) records an earlier edition.

Use uv and CPython 3.14.10 for the Template environment. The renderer also
needs Pandoc 3.14 with a matching pandoc-crossref, XeLaTeX, BibTeX and
Poppler. Install Linux Libertine, Linux Biolinum and DejaVu Sans Mono and
the TeX packages in the
[preamble](manuscript/preamble.md), including `soul` for the shared renderer and the TeX distribution's `tufte.bst`
bibliography style.
Inline diagrams require Mermaid CLI 12.2.0 (`mmdc`) and a compatible Chrome
or Chromium installation that can open Mermaid CLI's packaged local page.
Set `PUPPETEER_EXECUTABLE_PATH` to your browser executable if Mermaid
cannot discover it. On workers that require an approved sandboxed launch
profile, place that profile in `.puppeteer.json` at the disposable project
root or one of its ancestor directories. The pinned Mermaid profile expects
`NODE_PATH` and `NODE_OPTIONS` to be unset.

Use Node.js 24 on `PATH` for the pinned renderer. Before Stage 03, check that
`node --version` reports `v24.x.y` and `mmdc --version` reports `12.2.0`.

## Render from a committed checkout

Run this from the project root. The temporary checkout keeps current
render outputs separate from the retained edition and your working files.

```bash
set -e
source_checkout="$(pwd -P)"
source_commit="$(git rev-parse HEAD)"
scratch="$(mktemp -d)"
renderer="$scratch/template"
renderer_runtime=3.14.10
renderer_env="$renderer/.venv"
project="$renderer/projects/working/OmniLatticeTextbook"

git clone https://github.com/docxology/template.git "$renderer"
git -C "$renderer" checkout --detach 87704feae0a4490ef7dad9c931d268e8c30273c2
mkdir -p "$renderer/projects/working"
git clone "$source_checkout" "$project"
git -C "$project" checkout --detach "$source_commit"

cd "$project"
mkdir -p output/figures
cp -a rendered/build-snapshot/figures/. output/figures/
ln -s ../output docs/output

cd "$renderer"
UV_PROJECT_ENVIRONMENT="$renderer_env" uv sync --locked --python "$renderer_runtime"
renderer_python="$renderer_env/bin/python"
test "$("$renderer_python" --version)" = "Python $renderer_runtime"
cd "$project"
PYTHONPATH=src "$renderer_python" - <<'PYTHON'
from pathlib import Path
from visualization.registry import write_figure_registry

write_figure_registry(Path("docs/manuscript"), Path("output/figures"))
PYTHON
"$renderer_python" scripts/analysis.py
cd "$renderer"
unset NODE_PATH NODE_OPTIONS
UV_PROJECT_ENVIRONMENT="$renderer_env" uv run --no-sync --python "$renderer_runtime" \
  python scripts/pipeline/stage_03_render.py \
  --skip-manuscript-hydration --project working/OmniLatticeTextbook
UV_PROJECT_ENVIRONMENT="$renderer_env" uv run --no-sync --python "$renderer_runtime" \
  python scripts/pipeline/stage_04_validate.py --project working/OmniLatticeTextbook
printf '%s\n' "$project/output"
```

The build starts with the retained chapter and gallery figures and
regenerates their accessibility registry from the current source.
The generated `docs/output` link resolves chapter-relative figure paths and routes inline Mermaid assets into the fresh project
output. This book has no substitution variables, so the pinned renderer
can read `docs/manuscript/` directly. The legacy byte-copy command remains
available for integrations that specifically use an injected manuscript.

Find the combined editions under `output/pdf/`, `output/web/index.html`,
`output/docx/`, and `output/epub/`. Read the current source composition,
validation, evidence and provenance reports under `output/reports/`.
Slides are disabled in the configuration. The PDF uses numeric citations to
disambiguate the same-author, same-year corpus. The bibliography retains all
original records and URLs; web and office editions use Pandoc's citations.

Use bracketed citations such as `[@mendez2026catalog]` with the numeric
`tufte` bibliography. Write a narrative author's name in prose before the
bracketed citation. A bare citation key asks Natbib for an author label that
this style omits. The standalone source tests check Pandoc's citation output
when Pandoc is on `PATH`.

XeLaTeX uses DejaVu Sans Mono for code, including Greek letters and
approximation signs in comments. Use inline math for mathematical operators
in prose. After a fresh build, inspect the combined PDF and check the text
and log for `(author?)` and `Missing character:` respectively.

## Automated clean-checkout render gate

After installing the pinned toolchain above, run the local release gate:

```bash
uv run --locked python scripts/verify_clean_checkout_render.py
```

It clones the pinned Template commit and the current committed textbook into a
temporary clean checkout, executes Stages 03 and 04, validates every configured
format plus section/stub/token/figure/receipt completeness, and archives a small
JSON report at
[`rendered/verification/clean-checkout-render.json`](../rendered/verification/README.md).
The gate exits non-zero on any missing artifact or failed check; the report
records the exact textbook commit, Template commit, tool versions, and checks.

## Replay the four-reader diagram check

For a compatibility replay of textbook source `b864247c014ba77d4034cbc155fc903fa0a3a39e`,
use the build above with signed Template commit
`e930af3aab8695b1986089775b4b3a4fdc42f623` in the renderer checkout command
and install its locked core environment with `uv sync --locked --no-dev`.
The replay used CPython 3.14.10, Mermaid CLI 12.2.0, Puppeteer 25.16.0
and Chrome Headless Shell 156.0.8078.47. The PDF, HTML, DOCX and EPUB each
contained all 36 inline diagrams, and Stage 04 passed all nine checks.
The commit records the renderer used for this verification. The issue
comment records the reader hashes and the remaining PDF glyph issue.
[Verification and digests](https://github.com/docxology/OmniLatticeTextbook/issues/10#issuecomment-7361759306)

## Recompute figures and check the model examples

Use the locked CPython 3.14.10 textbook environment to recompute figures for a
retained build. The plotting dependencies selected by the Python 3.15
development environment can produce different image dimensions.
Run from a separate worktree because the figure producer also writes the
configured cover in `docs/manuscript/assets/cover/`. The [visualization
guide](visualization_guide.md) explains the producers.

```bash
figure_env="$(mktemp -d)/venv"
UV_PROJECT_ENVIRONMENT="$figure_env" uv sync --locked --python 3.14.10 --extra visuals
"$figure_env/bin/python" - <<'PYTHON'
import sys
from importlib.metadata import version

expected = {
    "contourpy": "1.3.3",
    "kiwisolver": "1.5.0",
    "matplotlib": "3.10.9",
    "numpy": "2.4.6",
    "pyyaml": "6.0.3",
}
observed = {name: version(name) for name in expected}
if sys.version_info[:3] != (3, 14, 10) or observed != expected:
    raise SystemExit(f"Unexpected figure environment {sys.version}, {observed}")
PYTHON
"$figure_env/bin/python" scripts/generate_figures.py
"$figure_env/bin/python" scripts/generate_diagrams.py
```

From a textbook checkout, use the local tools for the complete-manuscript
audit and model fixtures.

```bash
uv run --locked python scripts/audit_textbook_quality.py --require-complete
uv run --locked --extra dev python -m pytest tests/test_models.py
```

The [testing guide](testing_guide.md) gives the broader integration and
coverage commands. These tests verify the mathematical fixtures and the
declared document contract. Claims from the source corpus retain the
evidence boundaries stated in the textbook.
