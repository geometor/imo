"""Public package interface for ``geometor.imo``."""

from __future__ import annotations

from .app import main, run
from .catalog import (
    DOMAIN_LABELS,
    GEOMETRY_SUBTYPES,
    CatalogEntrySpec,
    IMOCatalog,
    IMOProblem,
    assert_no_floats,
    load_catalog_manifest,
    normalize_problem_id,
)
from .present import build_site_docs
from .render import render_all_figures, render_solution_figure
from .workbench import (
    CheckResult,
    SolutionSpec,
    VerificationReport,
    all_solutions,
    assert_model_exact,
    get_solution,
    imo_solution,
    scaffold_solution,
    verify_solution,
)

__version__ = "0.1.0"

__all__ = [
    "CatalogEntrySpec",
    "CheckResult",
    "DOMAIN_LABELS",
    "GEOMETRY_SUBTYPES",
    "IMOCatalog",
    "IMOProblem",
    "SolutionSpec",
    "VerificationReport",
    "__version__",
    "all_solutions",
    "assert_model_exact",
    "assert_no_floats",
    "build_site_docs",
    "get_solution",
    "imo_solution",
    "load_catalog_manifest",
    "main",
    "normalize_problem_id",
    "render_all_figures",
    "render_solution_figure",
    "run",
    "scaffold_solution",
    "verify_solution",
]
