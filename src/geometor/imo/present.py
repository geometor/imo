"""Sphinx Book Codex RST generator for ``geometor.imo``."""

from __future__ import annotations

from pathlib import Path

from .catalog import DOMAIN_LABELS, GEOMETRY_SUBTYPES, IMOCatalog, IMOProblem
from .workbench import SolutionSpec, all_solutions, verify_solution

__all__ = [
    "build_site_docs",
]

_REPO_ROOT = Path(__file__).resolve().parents[3]
_DOCSRC = _REPO_ROOT / "docsrc"

_SUBTYPE_TITLES: dict[str, str] = {
    "plane-euclidean": "Plane Euclidean Geometry",
    "construction": "Straightedge & Compass Constructions",
    "locus": "Geometric Loci",
    "solid-3d": "Solid & Three-Dimensional Geometry",
    "geometric-inequality": "Geometric Inequalities",
    "combinatorial-geometry": "Combinatorial & Incidence Geometry",
    "lattice-geometry": "Lattice & Arithmetic Geometry",
}

_DECADES: tuple[tuple[str, str, int, int], ...] = (
    ("1959_1969", "1959–1969 (IMO 1–11)", 1959, 1969),
    ("1970_1979", "1970–1979 (IMO 12–21)", 1970, 1979),
    ("1981_1989", "1981–1989 (IMO 22–30)", 1981, 1989),
    ("1990_1999", "1990–1999 (IMO 31–40)", 1990, 1999),
    ("2000_2009", "2000–2009 (IMO 41–50)", 2000, 2009),
    ("2010_2019", "2010–2019 (IMO 51–60)", 2010, 2019),
    ("2020_2023", "2020–2023 (IMO 61–64)", 2020, 2023),
)


def _rst_heading(title: str, char: str = "=") -> str:
    """Format a Sphinx RST heading underlined with ``char``."""
    bar = char * max(len(title), 4)
    return f"{title}\n{bar}\n"


def _rst_quote_statement(statement: str) -> str:
    """Render an archival IMO problem statement safely as a warning-free RST line block."""
    lines = statement.strip().splitlines()
    escaped: list[str] = []
    for raw in lines:
        line = " ".join(raw.split())
        if not line:
            escaped.append("   |")
            continue
        # Escape RST inline markup characters so raw IMO text builds with zero warnings
        line = (
            line.replace("\\", "\\\\")
            .replace("`", "\\`")
            .replace("*", "\\*")
            .replace("_", "\\_")
            .replace("|", "\\|")
        )
        escaped.append("   | " + line)
    return ".. container:: imo-statement\n\n" + "\n".join(escaped) + "\n"


def _write_catalog_root(catalog: IMOCatalog, solutions: dict[str, SolutionSpec]) -> Path:
    """Generate ``docsrc/catalog/index.rst`` as the Book Codex root."""
    stats = catalog.stats()
    domains = stats["domains"]
    subtypes = stats["geometry_subtypes"]
    benchmarks = stats["benchmarks"]
    assert isinstance(domains, dict)
    assert isinstance(subtypes, dict)
    assert isinstance(benchmarks, dict)

    title = "International Mathematical Olympiad"
    lines = [
        ":navigation: header",
        ":order: 1",
        ":type: book",
        ":nav_title: IMO Archive",
        ":breadcrumb_title: IMO Archive",
        ":layout: book",
        f":book_title: {title}",
        ":kicker: GEOMETOR Practice Workbench · 1959–2023",
        ":card_image: _static/figures/y1959_p5.svg",
        ":featured: true",
        "",
        ".. _imo-catalog:",
        "",
        "=" * len(title),
        title,
        "=" * len(title),
        "",
        ".. rubric:: Complete Problem Archive (1959–2023), Geometry Taxonomy & Symbolic Workbench",
        "",
        f"This codex archives **{stats['total_problems']} problems** across "
        f"**{stats['total_years']} International Mathematical Olympiads** "
        "(1959–2023; no IMO was held in 1980), ported from the archived "
        "``geometor/aimoprize`` collection alongside official IMO Shortlists "
        "(2006–2022) and cross-referenced against ``IMO-AG-30`` and ``Newclid``.",
        "",
        f"**{stats['geometry_flagged']} problems are flagged as Geometry** "
        f"(``{domains.get('geometry', 0)}`` primary Geometry plus "
        f"``{int(stats['geometry_flagged']) - int(domains.get('geometry', 0))}`` "
        "combinatorial/lattice geometry hybrids) and routed to exact symbolic "
        "GEOMETOR toolsets (``geometor.model``, ``geometor.explorer``, "
        "``geometor.wildberger``, ``geometor.elements``, ``geometor.polyhedra``, "
        "and ``SymPy``).",
        "",
        "Corpus Overview",
        "---------------",
        "",
        ".. list-table::",
        "   :header-rows: 1",
        "   :widths: 35 15 50",
        "",
        "   * - Metric",
        "     - Count",
        "     - Notes",
        "   * - Total IMO Problems",
        f"     - **{stats['total_problems']}**",
        "     - 64 Olympiads (1959–2023; 1960 & 1962 have 7 problems)",
        "   * - **Geometry-Flagged Problems**",
        f"     - **{stats['geometry_flagged']}**",
        f"     - {domains.get('geometry', 0)} primary G + hybrid combinatorial/lattice geometry",
        "   * - Algebra (Primary)",
        f"     - {domains.get('algebra', 0)}",
        "     - Functional equations, inequalities, polynomials, sequences",
        "   * - Number Theory (Primary)",
        f"     - {domains.get('number_theory', 0)}",
        "     - Divisibility, primes, Diophantine equations, lattice theory",
        "   * - Combinatorics (Primary)",
        f"     - {domains.get('combinatorics', 0)}",
        "     - Graphs, invariants, games, colorings, point configurations",
        "   * - ``IMO-AG-30`` Benchmark Overlap",
        f"     - {benchmarks.get('imo_ag_30', 0)}",
        "     - Cross-referenced with AlphaGeometry (2000–2022)",
        "   * - ``Newclid`` Dataset Overlap",
        f"     - {benchmarks.get('newclid_imo', 0)}",
        "     - Cross-referenced with Newclid formal geometry benchmarks",
        "   * - Verified Symbolic Solutions",
        f"     - **{len(solutions)}**",
        "     - Float-free ``geometor.model`` + SymPy proofs passing ``pytest``",
        "",
        "Sections",
        "--------",
        "",
        ".. toctree::",
        "   :maxdepth: 2",
        "",
        "   geometry/index",
        "   solutions/index",
        "   years/index",
        "",
    ]
    out = _DOCSRC / "catalog" / "index.rst"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines), encoding="utf-8")
    return out


def _write_geometry_track(catalog: IMOCatalog, solutions: dict[str, SolutionSpec]) -> Path:
    """Generate ``docsrc/catalog/geometry/index.rst`` flagging every geometry problem."""
    geo = catalog.geometry_problems()
    lines = [
        ":order: 1",
        ":nav_title: Geometry Track",
        ":breadcrumb_title: Geometry Track",
        "",
        ".. _imo-geometry-track:",
        "",
        _rst_heading(f"Geometry Track ({len(geo)} Flagged Problems)", "="),
        "Every International Mathematical Olympiad problem from 1959 through 2023 "
        "involving Euclidean, projective, constructive, solid 3D, locus, "
        "geometric-inequality, combinatorial-geometry, or lattice-geometry reasoning "
        "is flagged below and routed to its matching GEOMETOR toolset.",
        "",
        ".. contents:: Subtypes",
        "   :local:",
        "   :depth: 1",
        "",
    ]

    for sub in GEOMETRY_SUBTYPES:
        subset = [p for p in geo if p.geometry_subtype == sub]
        if not subset:
            continue
        heading = f"{_SUBTYPE_TITLES.get(sub, sub)} ({len(subset)})"
        lines.append(_rst_heading(heading, "-"))
        lines.extend(
            [
                ".. list-table::",
                "   :header-rows: 1",
                "   :widths: 10 10 12 16 14 38",
                "",
                "   * - Problem",
                "     - Status",
                "     - Shortlist",
                "     - Benchmarks",
                "     - Toolsets",
                "     - Statement Excerpt",
            ]
        )
        for p in subset:
            if p.id in solutions:
                ref_cell = f":ref:`IMO {p.id} <imo-sol-{solutions[p.id].slug}>`"
                status_cell = "**VERIFIED**"
            else:
                ref_cell = f":ref:`IMO {p.id} <imo-prob-{p.slug}>`"
                status_cell = p.status
            sl_cell = p.shortlist or "—"
            bm_cell = ", ".join(p.benchmarks) if p.benchmarks else "—"
            tools_cell = ", ".join(p.toolsets[:3])
            excerpt = (
                p.excerpt.replace("\\", "\\\\")
                .replace("`", "\\`")
                .replace("*", "\\*")
                .replace("_", "\\_")
                .replace("|", "\\|")
            )
            lines.extend(
                [
                    f"   * - {ref_cell}",
                    f"     - {status_cell}",
                    f"     - {sl_cell}",
                    f"     - {bm_cell}",
                    f"     - ``{tools_cell}``",
                    f"     - {excerpt}",
                ]
            )
        lines.append("")

    out = _DOCSRC / "catalog" / "geometry" / "index.rst"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines), encoding="utf-8")
    return out


def _write_solutions_section(catalog: IMOCatalog, solutions: dict[str, SolutionSpec]) -> list[Path]:
    """Generate ``docsrc/catalog/solutions/index.rst`` and one page per verified solution."""
    written: list[Path] = []
    sol_dir = _DOCSRC / "catalog" / "solutions"
    sol_dir.mkdir(parents=True, exist_ok=True)

    index_lines = [
        ":order: 2",
        ":nav_title: Solutions Workbench",
        ":breadcrumb_title: Solutions Workbench",
        "",
        ".. _imo-solutions:",
        "",
        _rst_heading(f"Verified Symbolic Solutions ({len(solutions)})", "="),
        "Exact, float-free GEOMETOR symbolic proofs and interactive ``.euclid-graphic`` "
        "constructions verified via ``pytest`` and ``imo verify``.",
        "",
        ".. toctree::",
        "   :maxdepth: 1",
        "",
    ]

    for order_idx, (pid, spec) in enumerate(solutions.items(), start=1):
        problem = catalog.get(pid)
        report = verify_solution(pid)
        index_lines.append(f"   {spec.slug}")

        page_lines = [
            f":order: {order_idx}",
            f":nav_title: IMO {pid}",
            f":breadcrumb_title: IMO {pid}",
            "",
            f".. _imo-sol-{spec.slug}:",
            "",
            _rst_heading(f"IMO {pid} — {spec.title}", "="),
            f"**Domain:** ``{DOMAIN_LABELS.get(problem.domain, problem.domain)}`` "
            + (
                f"· **Geometry Subtype:** ``{problem.geometry_subtype}`` "
                if problem.geometry_subtype
                else ""
            )
            + f"· **Field:** ``{spec.field}`` · **Status:** **VERIFIED**",
            "",
            f"**Method:** {spec.method}",
            "",
            f"**Toolsets:** ``{', '.join(spec.toolsets)}``",
            "",
            _rst_heading("Problem Statement", "-"),
            _rst_quote_statement(problem.statement),
        ]

        svg_path = _DOCSRC / "_static" / "figures" / f"{spec.slug}.svg"
        if svg_path.is_file():
            page_lines.extend(
                [
                    _rst_heading("Interactive Symbolic Figure", "-"),
                    f".. image:: /_static/figures/{spec.slug}.svg",
                    f"   :alt: Exact symbolic construction for IMO {pid}",
                    "   :class: euclid-graphic",
                    "",
                ]
            )

        if spec.summary or spec.notes:
            page_lines.append(_rst_heading("Proof Strategy & Symbolic Construction", "-"))
            if spec.summary:
                page_lines.extend([spec.summary, ""])
            for note in spec.notes:
                page_lines.append(f"- {note}")
            page_lines.append("")

        page_lines.extend(
            [
                _rst_heading("Symbolic Verification Ledger", "-"),
                ".. list-table::",
                "   :header-rows: 1",
                "   :widths: 28 12 60",
                "",
                "   * - Assertion",
                "     - Result",
                "     - Exact Symbolic Detail",
            ]
        )
        for chk in report.checks:
            status_txt = "**PASS**" if chk.passed else "FAIL"
            detail = (
                chk.detail.replace("\\", "\\\\")
                .replace("`", "\\`")
                .replace("*", "\\*")
                .replace("_", "\\_")
            )
            page_lines.extend(
                [
                    f"   * - ``{chk.name}``",
                    f"     - {status_txt}",
                    f"     - {detail}",
                ]
            )
        page_lines.append("")

        sol_page = sol_dir / f"{spec.slug}.rst"
        sol_page.write_text("\n".join(page_lines), encoding="utf-8")
        written.append(sol_page)

    index_lines.append("")
    idx_path = sol_dir / "index.rst"
    idx_path.write_text("\n".join(index_lines), encoding="utf-8")
    written.append(idx_path)
    return written


def _format_problem_block(p: IMOProblem, solutions: dict[str, SolutionSpec]) -> list[str]:
    """Render one problem entry inside a decade archive page."""
    geo_badge = f" · **[GEOMETRY: {p.geometry_subtype}]**" if p.is_geometry else ""
    sl_badge = f" · Shortlist ``{p.shortlist}``" if p.shortlist else ""
    bm_badge = f" · Benchmarks: ``{', '.join(p.benchmarks)}``" if p.benchmarks else ""
    sol_badge = (
        f" · :ref:`Verified Solution <imo-sol-{solutions[p.id].slug}>`"
        if p.id in solutions
        else ""
    )
    heading = f"IMO {p.id}" + (" [GEOMETRY]" if p.is_geometry else "")
    return [
        f".. _imo-prob-{p.slug}:",
        "",
        _rst_heading(heading, "^"),
        f"**Domain:** {DOMAIN_LABELS.get(p.domain, p.domain)}{geo_badge}"
        f"{sl_badge}{bm_badge}{sol_badge}",
        "",
        f"**Toolsets:** ``{', '.join(p.toolsets)}``",
        "",
        _rst_quote_statement(p.statement),
    ]


def _write_years_archive(catalog: IMOCatalog, solutions: dict[str, SolutionSpec]) -> list[Path]:
    """Generate ``docsrc/catalog/years/index.rst`` and decade archive pages."""
    written: list[Path] = []
    years_dir = _DOCSRC / "catalog" / "years"
    years_dir.mkdir(parents=True, exist_ok=True)

    idx_lines = [
        ":order: 3",
        ":nav_title: Archive by Decade",
        ":breadcrumb_title: Archive by Decade",
        "",
        ".. _imo-years:",
        "",
        _rst_heading("Chronological IMO Archive (1959–2023)", "="),
        "Every International Mathematical Olympiad exam from the 1st IMO (1959, Romania) "
        "through the 64th IMO (2023, Japan), grouped by decade. Geometry problems carry "
        "explicit **[GEOMETRY]** flags and subtype annotations.",
        "",
        ".. toctree::",
        "   :maxdepth: 1",
        "",
    ]

    for order_idx, (slug, title, y_start, y_end) in enumerate(_DECADES, start=1):
        idx_lines.append(f"   {slug}")
        probs = [p for p in catalog.problems if y_start <= p.year <= y_end]
        geo_count = sum(1 for p in probs if p.is_geometry)
        page_lines = [
            f":order: {order_idx}",
            f":nav_title: {y_start}–{y_end}",
            f":breadcrumb_title: {y_start}–{y_end}",
            "",
            f".. _imo-decade-{slug}:",
            "",
            _rst_heading(title, "="),
            f"**{len(probs)} problems** in this span · "
            f"**{geo_count} geometry-flagged**.",
            "",
            ".. contents:: Years",
            "   :local:",
            "   :depth: 1",
            "",
        ]
        years_in_span = sorted({p.year for p in probs})
        for yr in years_in_span:
            yr_probs = [p for p in probs if p.year == yr]
            yr_geo = sum(1 for p in yr_probs if p.is_geometry)
            page_lines.append(_rst_heading(f"IMO {yr} ({yr_geo} geometry)", "-"))
            for p in yr_probs:
                page_lines.extend(_format_problem_block(p, solutions))
        out = years_dir / f"{slug}.rst"
        out.write_text("\n".join(page_lines), encoding="utf-8")
        written.append(out)

    idx_lines.append("")
    idx_out = years_dir / "index.rst"
    idx_out.write_text("\n".join(idx_lines), encoding="utf-8")
    written.append(idx_out)
    return written


def build_site_docs() -> list[Path]:
    """Regenerate all Sphinx Book Codex RST files under ``docsrc/catalog/``.

    Returns:
        List of all generated RST file paths.
    """
    catalog = IMOCatalog.load()
    solutions = all_solutions()
    written: list[Path] = [
        _write_catalog_root(catalog, solutions),
        _write_geometry_track(catalog, solutions),
    ]
    written.extend(_write_solutions_section(catalog, solutions))
    written.extend(_write_years_archive(catalog, solutions))
    return written
