# Versioning and releases

`2026.12.31` is the planned software version. The book remains edition
`0.1`. The [retained PDF](../../rendered/reader-v0.1.2/README.md) belongs
to `0.1.2` and keeps its source, checksum and
[original citation](https://github.com/docxology/OmniLatticeTextbook/blob/6d71b7e2b6bb0569741b7b6dbd3a21dc0ea44c8c/CITATION.cff).

Use `YYYY.MM.DD` for a new development version, adding `.N` for a same-day
revision. Update the package, `pyproject.toml`, lockfile, project skill,
citation, CodeMeta and Zenodo metadata. Align the `book.version` and
`paper.version` fields in the manuscript configuration and its example.
Keep the edition independent. Use `## [YYYY.MM.DD] (planned)` below
`Unreleased` and omit `date-released` until publication.

Before publishing, run the [source checks](../verification.md) and
[clean reader build](../rendering.md). Review the generated outputs and
add versioned notes under `docs/releases/`. Record the actual release date
and any identifiers assigned by the deposit service. Tag only with
maintainer authorization. Never move or delete tags or minted DOIs.
