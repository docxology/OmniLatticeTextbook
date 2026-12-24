"""Thin orchestrator: generate matplotlib figures the manuscript references.

Delegates chapter plots to ``visualization.plots.generate_all_figures``, the
optional format gallery to ``visualization.gallery.generate_gallery_figures``,
the deterministic book cover to ``visualization.plots.omnilattice_cover``
(written to ``docs/manuscript/assets/cover/`` per ``book.cover`` in the
manuscript config), and registry emission to
``visualization.registry.write_figure_registry``.
Default output: ``<project_root>/output/figures/``. Prints each path for
manifest collection by the pipeline.
"""

from __future__ import annotations

import argparse
from pathlib import Path

from _bootstrap import PROJECT as PROJECT_DIR, ensure_project_paths

ensure_project_paths()


def main() -> int:
    """CLI entry point."""
    from textbook_logging import get_logger
    from textbook.config import cover_image_path, is_confined_to, load_config, validate_config
    from visualization.gallery import generate_gallery_figures
    from visualization.plots import generate_all_figures, omnilattice_cover
    from visualization.registry import write_figure_registry

    logger = get_logger(__name__)
    parser = argparse.ArgumentParser(description="Generate all template_textbook figures")
    parser.add_argument("--output-dir", type=Path, default=PROJECT_DIR / "output" / "figures")
    parser.add_argument(
        "--no-gallery",
        action="store_true",
        help="Skip the plot-type gallery (figures/gallery/).",
    )
    args = parser.parse_args()
    config = load_config()
    config_problems = validate_config(config)
    if config_problems:
        for problem in config_problems:
            print(f"[generate_figures] invalid config: {problem}")
        return 1
    paths = generate_all_figures(args.output_dir)
    for path in paths:
        print(f"  ✓ {path}")

    # The book cover is a tracked manuscript asset, not an output/ artifact:
    # regenerate it from config's book.cover.image location.
    manuscript_dir = (PROJECT_DIR / "docs" / "manuscript").resolve()
    cover_path = cover_image_path(config, manuscript_dir)
    cover_dir = cover_path.parent
    if not is_confined_to(cover_dir, manuscript_dir):
        print(f"[generate_figures] refusing to write cover outside manuscript: {cover_dir}")
        return 1
    cover_path = omnilattice_cover(cover_dir)
    print(f"  ✓ {cover_path}")
    paths.append(cover_path)
    if not args.no_gallery:
        gallery_paths = generate_gallery_figures(args.output_dir / "gallery")
        for path in gallery_paths:
            print(f"  ✓ {path}")
        paths += gallery_paths
    registry_path = write_figure_registry(PROJECT_DIR / "docs" / "manuscript", args.output_dir)
    print(f"  ✓ {registry_path}")
    paths.append(registry_path)
    logger.info("Generated %d figures → %s", len(paths), args.output_dir)
    print(f"[generate_figures] {len(paths)} figures → {args.output_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
