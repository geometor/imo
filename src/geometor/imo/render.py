"""Canonical `.euclid-graphic` SVG renderer backed by ``geometor.explorer.render``."""

from __future__ import annotations

from pathlib import Path

from geometor.explorer.render import write_model_svg

from .workbench import all_solutions, assert_model_exact

__all__ = [
    "FIGURES_DIR",
    "render_all_figures",
    "render_solution_figure",
]

_REPO_ROOT = Path(__file__).resolve().parents[3]
FIGURES_DIR = _REPO_ROOT / "docsrc" / "_static" / "figures"


def render_solution_figure(
    problem_id: str,
    *,
    output_dir: Path | None = None,
) -> Path | None:
    """Render one registered geometric IMO solution via ``geometor.explorer.render``.

    Args:
        problem_id: Canonical IMO problem identifier (e.g. ``'1959/4'``).
        output_dir: Target directory (defaults to ``docsrc/_static/figures``).

    Returns:
        Path to the written SVG file, or ``None`` if the solution has no geometric model.
    """
    solutions = all_solutions()
    spec = solutions.get(problem_id)
    if spec is None or spec.build_model_fn is None:
        return None
    model = spec.build_model_fn()
    assert_model_exact(model)
    target_dir = output_dir or FIGURES_DIR
    target_dir.mkdir(parents=True, exist_ok=True)
    out_path = target_dir / f"{spec.slug}.svg"
    return write_model_svg(
        model,
        out_path,
        graphic_id=f"imo-{spec.slug}",
        classes=["euclid-graphic", "imo-diagram"],
        include_style=True,
        embed_model_json=False,
        clip_lines=True,
        three_vertex_segments=True,
        smart_labels=True,
    )


def render_all_figures(*, output_dir: Path | None = None) -> list[Path]:
    """Render `.euclid-graphic` SVGs for all registered geometric IMO solutions.

    Args:
        output_dir: Target directory (defaults to ``docsrc/_static/figures``).

    Returns:
        List of generated SVG file paths.
    """
    written: list[Path] = []
    for pid, spec in all_solutions().items():
        if spec.build_model_fn is None:
            continue
        path = render_solution_figure(pid, output_dir=output_dir)
        if path is not None:
            written.append(path)
    return written
