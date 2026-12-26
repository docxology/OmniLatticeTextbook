# Clean-checkout render verification

Run the pinned clean-checkout render and validation gate from the project root:

```bash
uv run --locked python scripts/verify_clean_checkout_render.py
```

The gate requires the pinned toolchain described in
[the rendering guide](../../docs/rendering.md): uv, Git, Pandoc 3.14 with
matching pandoc-crossref, XeLaTeX, BibTeX, Poppler, Node.js 24, and Mermaid CLI
12.2.0. It clones the pinned Template commit and current textbook commit into a
temporary workspace, renders the configured formats, validates sections,
stubs, tokens, figures, artifacts, and receipts, and writes a small report to
`rendered/verification/clean-checkout-render.json`. Exit status is zero only
when every check passes.
