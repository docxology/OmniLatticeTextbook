# Question Banks

Self-check questions, one bank per chapter, graded by cognitive demand from
recall through application to synthesis. Try each question before reading its
answer. Use the companion lab to check a worked calculation.

## Choose a part

| Part | Practice |
| --- | --- |
| [Part 0 · Orientation and Methods](part_0/README.md) | Check register counts, notation, and octave conventions. |
| [Part I · Foundations](part_I/README.md) | Work through ratios, primes, interference, and equilibrium. |
| [Part II · Core Systems](part_II/README.md) | Compare the inputs and outputs of the worked models. |
| [Part III · Implementations, Companions, and Frontiers](part_III/README.md) | Check finite examples and reason about the evidence behind them. |

The `appendices.questions` list gives the complete bank order. The manuscript
and lab indexes give the corresponding readings and exercises.
[Book configuration](../config.yaml) · [Manuscript index](../README.md) · [Lab index](../labs/README.md)

## Convention

- **One bank per chapter.** A chapter with stem `<stem>` in part `<part>` has a
  bank at `questions/<part>/q_<stem>.md`.
- **Label.** Place `{#sec:q_<part>_<stem>}` on the H1.
- **Backlink.** Link the chapter in the opening paragraph with
  `[@sec:<part>_<stem>]`.
- **Display title.** The table of contents derives the title from the parent
  chapter. List the bank filename in the book configuration. [TOC implementation](../../../src/textbook/toc.py)

## Structure of a bank

Number the questions continuously across the three required sections.

1. **Recall** checks definitions and direct facts from the chapter.
2. **Application** applies a concept or a `textbook.models` function to a case.
3. **Synthesis** connects ideas across sections or chapters.

Each question carries an italicized parenthetical answer. The finished
manuscript passes the zero-stub audit.

## Adding or editing a bank

Add new bank filenames under `appendices.questions` in the book configuration
and run `uv run python scripts/scaffold_chapter.py` from the repository root
to create missing files. Follow the existing chapter, lab, and bank links
when editing an existing bank. [Authoring guide](../../authoring_guide.md)

Run these checks from the repository root.

```bash
uv run python scripts/audit_textbook_quality.py --require-complete
uv run --extra dev python -m pytest tests/test_manuscript_integrity.py
```

See the [question-bank contributor guide](AGENTS.md) for the shared editing contract.
