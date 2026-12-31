# Verification — OmniLatticeTextbook

Run these checks from a clean checkout:

```bash
python .github/scripts/check_manuscript.py
uv run --locked --extra dev python -m pytest .github/scripts/test_book_sources.py -q
python -m pytest -q
```

| Surface | Verified by |
| --- | --- |
| Tests | `python -m pytest -q` |
| Manuscript sources | the ordered book files listed in `docs/manuscript/config.yaml` exist, are non-empty, and contain no unresolved placeholders |
| Generated figures | The source gate checks chapter and appendix image paths against `rendered/build-snapshot/figures/`. The [clean build](rendering.md) stages these files under `output/figures/` and creates a temporary `docs/output` link. |
| Documentation | `docs/` pages and local links resolve |
| Versioning | planned CalVer `2026.12.31` agrees across software and manuscript metadata for edition `0.1` |

## Expected results

Tests pass and the repository satisfies the required checks of
`docs/repository-standard.md`. Record exact command output when changing
results, figures, or manuscript claims.
