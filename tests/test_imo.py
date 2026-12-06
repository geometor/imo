"""Comprehensive tests for ``geometor.imo`` archive, geometry flags, CLI, and solutions."""

from __future__ import annotations

from pathlib import Path

import pytest
import sympy as sp
from geometor.imo import (
    GEOMETRY_SUBTYPES,
    CatalogEntrySpec,
    IMOCatalog,
    __version__,
    all_solutions,
    assert_no_floats,
    load_catalog_manifest,
    normalize_problem_id,
    run,
    scaffold_solution,
    verify_solution,
)


def test_version_and_cli_smoke() -> None:
    """Verify semantic version and clean CLI commands."""
    assert __version__ == "0.1.0"
    assert run([]) == 0
    assert run(["summary"]) == 0
    assert run(["list", "--geometry", "--limit", "5"]) == 0
    assert run(["show", "1959/4"]) == 0
    assert run(["verify"]) == 0


def test_cli_help_exits_cleanly() -> None:
    """Verify ``--help`` exits cleanly with code ``0``."""
    with pytest.raises(SystemExit) as exc_info:
        run(["--help"])
    assert exc_info.value.code == 0


def test_archive_completeness_and_geometry_taxonomy() -> None:
    """Verify 386 IMO problems (1959-2023) and audited geometry flagging."""
    catalog = IMOCatalog.load()
    assert len(catalog.problems) == 386
    assert len(catalog.years) == 64
    assert 1959 in catalog.years
    assert 2023 in catalog.years
    assert 1980 not in catalog.years
    assert len(catalog.filter(year=1960)) == 7
    assert len(catalog.filter(year=1962)) == 7

    geo = catalog.geometry_problems()
    assert len(geo) == 156
    for problem in geo:
        assert problem.is_geometry is True
        assert problem.geometry_subtype in GEOMETRY_SUBTYPES
        assert len(problem.toolsets) >= 1

    # Every IMO-AG-30 and Newclid benchmark problem must be flagged as geometry
    ag30 = catalog.filter(benchmark="imo_ag_30")
    assert len(ag30) == 28
    assert all(p.is_geometry for p in ag30)

    # Confirm audited false positives are NOT flagged as geometry
    for non_geo_id in ("2004/3", "2004/4", "2009/5", "2018/3", "2023/5"):
        assert catalog.get(non_geo_id).is_geometry is False

    # Confirm audited true geometry problems ARE flagged
    for geo_id in ("1959/4", "1959/5", "1973/1", "1979/4", "1984/5", "1995/3", "2023/6"):
        assert catalog.get(geo_id).is_geometry is True


def test_normalize_problem_id() -> None:
    """Verify canonical problem ID normalization across common formats."""
    assert normalize_problem_id("1959/4") == "1959/4"
    assert normalize_problem_id("1959_p4") == "1959/4"
    assert normalize_problem_id("y1959_p4") == "1959/4"
    assert normalize_problem_id("1959-4") == "1959/4"
    assert normalize_problem_id((1959, 4)) == "1959/4"
    with pytest.raises(ValueError):
        normalize_problem_id("not-an-imo-id")


def test_catalog_manifest_and_float_guard() -> None:
    """Verify catalog manifest loading and floating-point prohibition guard."""
    entries = load_catalog_manifest()
    assert len(entries) == 156
    for item in entries:
        assert isinstance(item, CatalogEntrySpec)

    assert_no_floats(42)
    assert_no_floats(sp.Rational(3, 7) + sp.sqrt(3))
    with pytest.raises(TypeError):
        assert_no_floats(1.618)
    with pytest.raises(TypeError):
        assert_no_floats(sp.Float("1.5"))


def test_all_registered_solutions_verify_exact() -> None:
    """Verify every registered IMO solution passes exact symbolic checks."""
    solutions = all_solutions()
    assert "1959/4" in solutions
    assert "1959/5" in solutions
    for pid in solutions:
        report = verify_solution(pid)
        assert report.passed is True, f"IMO {pid} failed verification: {report}"
        assert len(report.checks) >= 2


def test_scaffold_solution_into_tmp_dir(tmp_path: Path) -> None:
    """Verify practice solution scaffolding works for geometry and non-geometry problems."""
    geo_path = scaffold_solution("1960/4", solutions_dir=tmp_path)
    assert geo_path.is_file()
    geo_src = geo_path.read_text(encoding="utf-8")
    assert "build_model" in geo_src
    assert 'IMO 1960/4' in geo_src

    alg_path = scaffold_solution("1959/1", solutions_dir=tmp_path)
    assert alg_path.is_file()
    assert "1959/1" in alg_path.read_text(encoding="utf-8")

    with pytest.raises(FileExistsError):
        scaffold_solution("1960/4", solutions_dir=tmp_path)
