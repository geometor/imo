"""Solution registration, exact symbolic verification, and practice scaffolding."""

from __future__ import annotations

import importlib
import pkgutil
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path

from geometor.model import Model

from .catalog import IMOCatalog, assert_no_floats, normalize_problem_id

__all__ = [
    "CheckResult",
    "SolutionSpec",
    "VerificationReport",
    "all_solutions",
    "assert_model_exact",
    "get_solution",
    "imo_solution",
    "scaffold_solution",
    "verify_solution",
]

_REGISTRY: dict[str, SolutionSpec] = {}
_DISCOVERED = False


@dataclass(frozen=True, slots=True)
class CheckResult:
    """Single symbolic proof check outcome."""

    name: str
    passed: bool
    detail: str = ""


@dataclass(frozen=True, slots=True)
class VerificationReport:
    """Aggregated verification result for one IMO solution."""

    problem_id: str
    title: str
    passed: bool
    checks: tuple[CheckResult, ...] = ()
    summary: str = ""
    has_model: bool = False


@dataclass(frozen=True, slots=True)
class SolutionSpec:
    """Registered exact symbolic solution for an IMO problem."""

    problem_id: str
    slug: str
    title: str
    method: str
    field: str
    toolsets: tuple[str, ...]
    verify_fn: Callable[[], VerificationReport]
    build_model_fn: Callable[[], Model] | None = None
    summary: str = ""
    notes: tuple[str, ...] = field(default_factory=tuple)


def assert_model_exact(model: Model) -> None:
    """Verify every point and circle radius in a ``geometor.model.Model`` is float-free.

    Args:
        model: Populated exact symbolic ``geometor.model.Model``.

    Raises:
        TypeError: If any coordinate or radius contains floating-point approximations.
    """
    for pt in model.points:
        assert_no_floats(pt.x)
        assert_no_floats(pt.y)
    for circle in model.circles:
        assert_no_floats(circle.center.x)
        assert_no_floats(circle.center.y)
        assert_no_floats(circle.radius)


def imo_solution(
    problem_id: str,
    *,
    title: str,
    method: str,
    field: str = "Q",
    toolsets: tuple[str, ...] = ("geometor.model", "sympy"),
    build_model_fn: Callable[[], Model] | None = None,
    summary: str = "",
    notes: tuple[str, ...] = (),
) -> Callable[[Callable[[], VerificationReport]], Callable[[], VerificationReport]]:
    """Register a solution verifier (and optional symbolic geometry model) in the workbench.

    Args:
        problem_id: Canonical IMO problem identifier such as ``'1959/4'``.
        title: Concise human-facing title for the solution.
        method: Brief description of proof strategy / symbolic engine.
        field: Exact algebraic number field or parametric ring (e.g. ``'Q(sqrt(3))'``).
        toolsets: Tuple of GEOMETOR / symbolic toolsets used.
        build_model_fn: Optional callable constructing an exact ``geometor.model.Model``.
        summary: Short prose summary of the proof idea.
        notes: Optional tuple of structured proof steps or remarks.

    Returns:
        Decorator registering the verifier function.
    """
    canonical = normalize_problem_id(problem_id)
    year_s, num_s = canonical.split("/")
    slug = f"y{year_s}_p{num_s}"

    def _decorator(fn: Callable[[], VerificationReport]) -> Callable[[], VerificationReport]:
        _REGISTRY[canonical] = SolutionSpec(
            problem_id=canonical,
            slug=slug,
            title=title,
            method=method,
            field=field,
            toolsets=tuple(toolsets),
            verify_fn=fn,
            build_model_fn=build_model_fn,
            summary=summary,
            notes=tuple(notes),
        )
        return fn

    return _decorator


def _discover_solutions() -> None:
    """Import every module inside :mod:`geometor.imo.solutions` once."""
    global _DISCOVERED
    if _DISCOVERED:
        return
    _DISCOVERED = True
    try:
        pkg = importlib.import_module("geometor.imo.solutions")
    except ImportError:
        return
    pkg_path = getattr(pkg, "__path__", None)
    if not pkg_path:
        return
    for info in sorted(pkgutil.iter_modules(pkg_path), key=lambda m: m.name):
        if info.name.startswith("_"):
            continue
        importlib.import_module(f"geometor.imo.solutions.{info.name}")


def all_solutions() -> dict[str, SolutionSpec]:
    """Return mapping of canonical IMO problem IDs to registered :class:`SolutionSpec`."""
    _discover_solutions()
    return dict(sorted(_REGISTRY.items()))


def get_solution(problem_id: str) -> SolutionSpec:
    """Return the registered :class:`SolutionSpec` for one IMO problem.

    Args:
        problem_id: Canonical or alternate problem identifier.

    Returns:
        Matching :class:`SolutionSpec`.

    Raises:
        KeyError: If no solution is registered for ``problem_id``.
    """
    _discover_solutions()
    canonical = normalize_problem_id(problem_id)
    if canonical not in _REGISTRY:
        msg = f"No registered solution for IMO {canonical}."
        raise KeyError(msg)
    return _REGISTRY[canonical]


def verify_solution(problem_id: str) -> VerificationReport:
    """Execute a registered solution's symbolic proof checks and float-free model audit.

    Args:
        problem_id: Canonical or alternate problem identifier.

    Returns:
        :class:`VerificationReport` summarizing all assertions.
    """
    spec = get_solution(problem_id)
    report = spec.verify_fn()
    checks = list(report.checks)
    has_model = spec.build_model_fn is not None

    if spec.build_model_fn is not None:
        model = spec.build_model_fn()
        assert_model_exact(model)
        checks.append(
            CheckResult(
                name="model_exact_float_free",
                passed=True,
                detail=(
                    f"{len(model.points)} points, {len(model.lines)} lines, "
                    f"{len(model.circles)} circles verified 100% exact symbolic"
                ),
            )
        )

    passed = report.passed and all(c.passed for c in checks)
    return VerificationReport(
        problem_id=spec.problem_id,
        title=spec.title,
        passed=passed,
        checks=tuple(checks),
        summary=report.summary or spec.summary,
        has_model=has_model,
    )


def scaffold_solution(
    problem_id: str,
    *,
    solutions_dir: Path | None = None,
    overwrite: bool = False,
) -> Path:
    """Generate a ready-to-solve practice module for any IMO problem.

    Args:
        problem_id: Canonical or alternate IMO problem identifier (e.g. ``'1960/4'``).
        solutions_dir: Optional target directory (defaults to ``src/geometor/imo/solutions``).
        overwrite: When ``True``, replace an existing file.

    Returns:
        Path to the created Python module.

    Raises:
        FileExistsError: If the target file exists and ``overwrite`` is ``False``.
    """
    catalog = IMOCatalog.load(overlay_solutions=False)
    problem = catalog.get(problem_id)
    target_dir = solutions_dir or (Path(__file__).resolve().parent / "solutions")
    target_dir.mkdir(parents=True, exist_ok=True)
    target = target_dir / f"y{problem.year}_p{problem.number}.py"
    if target.exists() and not overwrite:
        msg = f"Solution module already exists: {target}"
        raise FileExistsError(msg)

    stmt_lines = "\n".join(f"    {line}" for line in problem.statement.splitlines())
    tool_tuple = ", ".join(repr(t) for t in problem.toolsets)

    if problem.is_geometry:
        body = f'''"""IMO {problem.id} — Exact Symbolic Geometry Solution Practice.

Problem statement:
{stmt_lines}
"""

from __future__ import annotations

import sympy as sp
from geometor.model import Model

from geometor.imo.workbench import CheckResult, VerificationReport, imo_solution


def build_model() -> Model:
    """Construct the exact symbolic geometric model for IMO {problem.id}.

    Returns:
        Float-free ``geometor.model.Model`` with ``auto_intersect=False``.
    """
    model = Model(name="imo_{problem.year}_p{problem.number}", auto_intersect=False)
    # Given: seed exact rational/algebraic coordinates (zero floats)
    _ = model.set_point(sp.Integer(0), sp.Integer(0), ID="A", classes=["given"])
    _ = model.set_point(sp.Integer(4), sp.Integer(0), ID="B", classes=["given"])
    # Construct: targeted lines, circles, model.intersect(...), model.subconstruction(...)
    return model


@imo_solution(
    "{problem.id}",
    title="IMO {problem.id} ({problem.geometry_subtype or 'geometry'})",
    method="geometor.model exact symbolic construction + SymPy proof",
    field="Q",
    toolsets=({tool_tuple},),
    build_model_fn=build_model,
    summary="Work-in-progress symbolic construction for IMO {problem.id}.",
)
def verify() -> VerificationReport:
    """Verify the symbolic geometric proof for IMO {problem.id}.

    Returns:
        :class:`VerificationReport` capturing all exact symbolic checks.
    """
    model = build_model()
    checks = (
        CheckResult(
            name="model_initialized",
            passed=len(model.points) >= 2,
            detail=f"{{len(model.points)}} exact seed points registered",
        ),
    )
    return VerificationReport(
        problem_id="{problem.id}",
        title="IMO {problem.id}",
        passed=all(c.passed for c in checks),
        checks=checks,
    )
'''
    else:
        body = f'''"""IMO {problem.id} — Symbolic Solution Practice.

Problem statement:
{stmt_lines}
"""

from __future__ import annotations

import sympy as sp

from geometor.imo.workbench import CheckResult, VerificationReport, imo_solution


@imo_solution(
    "{problem.id}",
    title="IMO {problem.id} ({problem.domain})",
    method="SymPy exact symbolic proof",
    field="Q",
    toolsets=({tool_tuple},),
    summary="Work-in-progress symbolic proof for IMO {problem.id}.",
)
def verify() -> VerificationReport:
    """Verify the symbolic proof for IMO {problem.id}.

    Returns:
        :class:`VerificationReport` capturing all exact symbolic checks.
    """
    n = sp.Symbol("n", integer=True, positive=True)
    checks = (
        CheckResult(
            name="symbolic_placeholder",
            passed=bool(sp.simplify(n - n) == 0),
            detail="Replace with full proof assertions.",
        ),
    )
    return VerificationReport(
        problem_id="{problem.id}",
        title="IMO {problem.id}",
        passed=all(c.passed for c in checks),
        checks=checks,
    )
'''
    target.write_text(body, encoding="utf-8")
    return target
