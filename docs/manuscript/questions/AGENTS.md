# Editing question banks

Follow the manuscript editing contract and use the question-bank index to find
the guide for each part. [Manuscript editing contract](../AGENTS.md) · [Question-bank index](README.md)

## Structure

- Keep one bank per configured chapter at `questions/<part>/q_<stem>.md`.
  Match `<part>` and `<stem>` to the chapter in the [book configuration](../config.yaml).
- Keep the unique `{#sec:q_<part>_<stem>}` label on the H1 and the chapter
  backlink `[@sec:<part>_<stem>]` in the opening paragraph.
- Keep the required Recall, Application, and Synthesis sections in order.
  Number questions continuously across them and give each an italicized
  parenthetical answer.
- Use the manuscript's registered citation keys and `#gl:<anchor>` links.
  Keep the finished bank free of stub markers.

## Changes

For an existing bank, keep the configured filename and check calculations
with the tested model used in the linked chapter or lab. For a new chapter
bank, add its entry under `appendices.questions`, then run the scaffold
command from the repository root. Follow the [authoring guide](../../authoring_guide.md).

Keep the per-part `README.md` and `AGENTS.md` as repository guides with paths
outside the `appendices.questions` list. The configured banks supply the
question appendix in the rendered book.

## Checks

```bash
uv run python scripts/audit_textbook_quality.py --require-complete
uv run --extra dev python -m pytest tests/test_manuscript_integrity.py
```
