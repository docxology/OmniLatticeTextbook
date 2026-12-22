# Visualization Guide

The figure and diagram generators use fixed inputs and shared styles. The
[plot tests](../tests/test_visualization.py) and [gallery tests](../tests/test_gallery.py)
compare bytes across repeated writes for selected PNGs within one environment.
Use the [pinned rendering environment](rendering.md) for release builds.
Byte identity across toolchain versions or separate reader builds requires
an artifact comparison.

## Figures: `src/visualization`

[`src/visualization/plots.py`](../src/visualization/plots.py) produces these
kinds of matplotlib figure:

1. **Worked figures** — four generic figures driven by the tested formalisms in
   [`src/textbook/models.py`](../src/textbook/models.py):
   - `plot_logistic_growth`
   - `plot_saturating_response`
   - `plot_exponential_decay`
   - `plot_linear_fit`
2. **Chapter figures** — `generate_chapter_figures()` uses the
   `<part_id>_<stem>.png` naming contract. The manuscript integrity test
   checks that matched chapter PNG references resolve under `output/figures/`
   and have filenames the generators can produce.

`generate_all_figures(output_dir, config=None)` produces all of them. The shared
helpers [`src/visualization/_scaffold.py`](../src/visualization/_scaffold.py)
(`new_figure`, `save_figure`) keep styling and the save path consistent.
See the [figure registry and gallery APIs](api/README.md#figure-registry-and-gallery)
for reader metadata and gallery output contracts.

The committed cover image
[`manuscript/assets/cover/omnilattice_cover.png`](manuscript/assets/cover/omnilattice_cover.png)
has its own repeat-write test. Regenerate it with `cover_art(output_dir)` from
[`src/visualization/plots.py`](../src/visualization/plots.py), then copy the
result over the tracked asset.

### The filename contract

Each chapter figure is named **`<part_id>_<stem>.png`** — for example
`part_0_octave-map.png`, `part_I_fractal-constant.png`. This exactly matches the
image path the chapter references:

```markdown
![Overview schematic …](../../output/figures/part_0_octave-map.png){#fig:part_0_octave-map width=90%}
```

Because the filename is derived from the same `ChapterRef` the manuscript uses,
a newly scaffolded chapter's figure path resolves the moment you run the
generator — no manual wiring.

### Generating figures

```bash
uv run python scripts/generate_figures.py                 # → output/figures/
uv run python scripts/generate_figures.py --output-dir <dir>
```

[`scripts/generate_figures.py`](../scripts/generate_figures.py) is a thin
orchestrator: it calls `generate_all_figures`, optionally
`generate_gallery_figures` (into `output/figures/gallery/`), writes
`figure_registry.json`, and prints each output path.

### Format gallery: `gallery_specs.yaml`

[`gallery_specs.yaml`](../src/visualization/gallery_specs.yaml) drives the appendix
format gallery the same way `diagram_specs.yaml` drives Mermaid diagrams.

## Diagrams: `src/mermaid`

[`src/mermaid/`](../src/mermaid) renders Mermaid diagrams from
[`diagram_specs.yaml`](../src/mermaid/diagram_specs.yaml), which holds **31**
specs (`concept_map`, the book's chapter-specific diagrams, and the generic
kind-examples):

- `load_specs()` reads the spec list.
- `build_flowchart()` / `build_source()` turn a spec into Mermaid source.
- `generate_all_diagrams(output_dir, specs_path=None)` writes every diagram. If
  the Mermaid CLI `mmdc` is available (`mmdc_available()`), each diagram renders
  to **PNG**; otherwise it falls back to a `.mmd` source file so a build never
  hard-fails on a missing optional tool.

```bash
uv run python scripts/generate_diagrams.py
```

Note: these are the *standalone* diagram assets. The **inline** `` ```mermaid ``
blocks required inside every chapter (31 of them across the 30 chapters —
`living-pem.md` carries two — plus five in `appendix_format_gallery.md`) are
rendered by the document renderer at build time, not by this generator.

## Figures in the pinned render

Use the [pinned build guide](rendering.md) to stage the registered figures and
render the book directly from the canonical source. Mermaid CLI and a
compatible browser are required for the inline diagrams in that build.
The standalone diagram generator can write Mermaid source files when
PNG rendering is unavailable.

The earlier integration's `scripts/z_generate_manuscript_variables.py`
still copies the source byte-for-byte into an injected `output/manuscript/`
tree. Keep it separate from the canonical editing tree and retained snapshot.

## Adding a real figure for a chapter

When you add a chapter, use the [authoring guide](authoring_guide.md) and
the figure steps below.

1. **Put the math in `src/`.** Add the computation to
   [`src/textbook/models.py`](../src/textbook/models.py) (or a new tested module)
   — never in the script. Add a test for it (no mocks; real numbers).
2. **Add a plot function** in `plots.py` that imports the model function, builds
   the figure with `_scaffold.new_figure`, and saves it with `save_figure` under
   the **same filename** the chapter references: `<part_id>_<stem>.png`. Override
   the placeholder by registering it in `generate_chapter_figures`.
3. **Regenerate** with `uv run python scripts/generate_figures.py` and confirm
   `output/figures/<part_id>_<stem>.png` exists.
4. **Update the chapter** so the figure caption and the `<!-- alt: ... -->`
   comment describe the real figure (the image path is already correct).
5. **Run the visualization tests** (see the [testing guide](testing_guide.md)):
   `uv run --locked --extra dev python -m pytest tests/test_visualization.py`.

Use fixed seeds, sizes, and colours, and keep timestamps out of the figure.
Check repeated output with the same inputs and plotting environment.
