"""Rich command-line interface for the ``geometor.imo`` practice workbench."""

from __future__ import annotations

import argparse
import random
from collections.abc import Sequence

from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from .catalog import DOMAIN_LABELS, GEOMETRY_SUBTYPES, IMOCatalog
from .present import build_site_docs
from .render import render_all_figures
from .workbench import all_solutions, scaffold_solution, verify_solution

__all__ = [
    "build_parser",
    "main",
    "run",
]


def build_parser() -> argparse.ArgumentParser:
    """Construct the command-line argument parser.

    Returns:
        Configured :class:`argparse.ArgumentParser` instance.
    """
    parser = argparse.ArgumentParser(
        prog="imo",
        description=(
            "International Mathematical Olympiad (1959–2023) • Problem archive, "
            "geometry taxonomy & GEOMETOR symbolic solution workbench"
        ),
    )
    sub = parser.add_subparsers(dest="command")

    sub.add_parser("summary", help="Show archive totals, geometry breakdown, and solved progress.")

    p_list = sub.add_parser("list", help="List IMO problems with geometry and domain filters.")
    p_list.add_argument(
        "-g",
        "--geometry",
        action="store_true",
        help="Show only geometry-flagged problems.",
    )
    p_list.add_argument(
        "-d",
        "--domain",
        default=None,
        help="Filter by primary domain (G/geometry, A/algebra, N/number_theory, C/combinatorics).",
    )
    p_list.add_argument(
        "--subtype",
        choices=list(GEOMETRY_SUBTYPES),
        default=None,
        help="Filter by geometry subtype.",
    )
    p_list.add_argument("--year", type=int, default=None, help="Filter by exact IMO year.")
    p_list.add_argument(
        "--decade",
        default=None,
        help="Filter by decade (e.g. 1950s, 1960s, 2020s).",
    )
    p_list.add_argument(
        "--benchmark",
        default=None,
        help="Filter by benchmark membership (imo_ag_30, newclid_imo, newclid_larger).",
    )
    p_list.add_argument(
        "--status",
        choices=["open", "verified"],
        default=None,
        help="Filter by practice solution status.",
    )
    p_list.add_argument("--search", default=None, help="Case-insensitive text search.")
    p_list.add_argument("--limit", type=int, default=40, help="Maximum rows to display.")

    p_show = sub.add_parser("show", help="Display full statement and metadata for one problem.")
    p_show.add_argument("problem_id", help="IMO problem ID such as 1959/4 or 1959_p4.")

    p_rand = sub.add_parser("random", help="Pick a random IMO problem for practice.")
    p_rand.add_argument("-g", "--geometry", action="store_true", help="Geometry problems only.")
    p_rand.add_argument(
        "--subtype",
        choices=list(GEOMETRY_SUBTYPES),
        default=None,
        help="Restrict random pick to one geometry subtype.",
    )
    p_rand.add_argument(
        "--open-only",
        action="store_true",
        help="Pick only among unsolved (open) problems.",
    )

    p_scaf = sub.add_parser(
        "scaffold",
        help="Generate a practice solution module under src/geometor/imo/solutions/.",
    )
    p_scaf.add_argument("problem_id", help="IMO problem ID such as 1960/4.")
    p_scaf.add_argument("--overwrite", action="store_true", help="Overwrite existing module.")

    p_ver = sub.add_parser("verify", help="Verify registered exact symbolic IMO solutions.")
    p_ver.add_argument(
        "problem_id",
        nargs="?",
        default=None,
        help="Optional single problem ID (omit to verify all registered solutions).",
    )

    sub.add_parser(
        "build-figures",
        help="Render .euclid-graphic SVGs for all verified geometric solutions.",
    )
    sub.add_parser(
        "build-site",
        help="Regenerate Sphinx Book Codex RST pages under docsrc/catalog/.",
    )
    return parser


def _cmd_summary(console: Console) -> int:
    """Render archive overview statistics."""
    catalog = IMOCatalog.load()
    stats = catalog.stats()
    domains = stats["domains"]
    subtypes = stats["geometry_subtypes"]
    benchmarks = stats["benchmarks"]
    statuses = stats["statuses"]
    assert isinstance(domains, dict)
    assert isinstance(subtypes, dict)
    assert isinstance(benchmarks, dict)
    assert isinstance(statuses, dict)

    span = stats["year_span"]
    assert isinstance(span, tuple)
    console.print(
        Panel(
            f"[bold cyan]GEOMETOR · International Mathematical Olympiad Archive[/bold cyan]\n"
            f"Years: [bold]{span[0]}–{span[1]}[/bold] ({stats['total_years']} Olympiads, "
            f"omitting 1980) · Total problems: [bold]{stats['total_problems']}[/bold]\n"
            f"Geometry-flagged: [bold yellow]{stats['geometry_flagged']}[/bold yellow] · "
            f"Verified solutions: [bold green]{statuses.get('verified', 0)}[/bold green]",
            expand=False,
        )
    )

    dom_table = Table(title="Primary Domains")
    dom_table.add_column("Domain", style="bold")
    dom_table.add_column("Count", justify="right")
    for key in ("geometry", "algebra", "number_theory", "combinatorics"):
        dom_table.add_row(DOMAIN_LABELS[key], str(domains.get(key, 0)))
    console.print(dom_table)

    sub_table = Table(title="Geometry-Flagged Subtypes")
    sub_table.add_column("Subtype", style="yellow")
    sub_table.add_column("Count", justify="right")
    for sub in GEOMETRY_SUBTYPES:
        if subtypes.get(sub, 0):
            sub_table.add_row(sub, str(subtypes[sub]))
    console.print(sub_table)

    bm_table = Table(title="Formal Geometry Benchmarks")
    bm_table.add_column("Benchmark", style="cyan")
    bm_table.add_column("Problems", justify="right")
    for key, val in sorted(benchmarks.items()):
        bm_table.add_row(key, str(val))
    console.print(bm_table)
    return 0


def _cmd_list(args: argparse.Namespace, console: Console) -> int:
    """Display filtered problem listing."""
    catalog = IMOCatalog.load()
    rows = catalog.filter(
        year=args.year,
        decade=args.decade,
        domain=args.domain,
        geometry_only=bool(args.geometry),
        subtype=args.subtype,
        benchmark=args.benchmark,
        status=args.status,
        query=args.search,
    )
    table = Table(title=f"IMO Problems ({len(rows)} matching; showing up to {args.limit})")
    table.add_column("ID", style="bold cyan", no_wrap=True)
    table.add_column("Dom", no_wrap=True)
    table.add_column("Geometry Flag", style="yellow", no_wrap=True)
    table.add_column("SL", no_wrap=True)
    table.add_column("Status", no_wrap=True)
    table.add_column("Excerpt")
    for p in rows[: args.limit]:
        geo_str = f"GEO:{p.geometry_subtype}" if p.is_geometry else ""
        st_str = "[green]verified[/green]" if p.status == "verified" else p.status
        table.add_row(p.id, p.domain_code, geo_str, p.shortlist or "", st_str, p.excerpt)
    console.print(table)
    return 0


def _cmd_show(problem_id: str, console: Console) -> int:
    """Display full details for a single IMO problem."""
    catalog = IMOCatalog.load()
    p = catalog.get(problem_id)
    geo_tag = f"[bold yellow]GEOMETRY ({p.geometry_subtype})[/bold yellow]" if p.is_geometry else ""
    meta = [
        f"[bold]Domain:[/bold] {DOMAIN_LABELS.get(p.domain, p.domain)} {geo_tag}".strip(),
        f"[bold]Status:[/bold] {p.status}",
        f"[bold]Shortlist:[/bold] {p.shortlist or '—'}",
        f"[bold]Benchmarks:[/bold] {', '.join(p.benchmarks) or '—'}",
        f"[bold]Toolsets:[/bold] {', '.join(p.toolsets)}",
        f"[bold]Exam PDF:[/bold] {p.pdf}",
    ]
    if p.shortlist_pdf:
        meta.append(f"[bold]Shortlist PDF:[/bold] {p.shortlist_pdf}")
    console.print(Panel("\n".join(meta) + "\n\n" + p.statement, title=f"IMO {p.id}", expand=False))
    return 0


def _cmd_verify(problem_id: str | None, console: Console) -> int:
    """Run exact symbolic verification for one or all registered solutions."""
    ids = [problem_id] if problem_id else list(all_solutions().keys())
    if not ids:
        console.print("[yellow]No solutions registered yet.[/yellow]")
        return 0
    all_ok = True
    for pid in ids:
        report = verify_solution(pid)
        badge = "[bold green]PASS[/bold green]" if report.passed else "[bold red]FAIL[/bold red]"
        console.print(f"{badge} IMO {report.problem_id} — {report.title}")
        for chk in report.checks:
            mark = "[green]✓[/green]" if chk.passed else "[red]✗[/red]"
            console.print(f"   {mark} {chk.name}: {chk.detail}")
        all_ok = all_ok and report.passed
    return 0 if all_ok else 1


def run(argv: Sequence[str] | None = None) -> int:
    """Execute the command-line workflow.

    Args:
        argv: Optional sequence of CLI arguments (uses ``sys.argv[1:]`` when ``None``).

    Returns:
        Exit code (``0`` on success).
    """
    parser = build_parser()
    args = parser.parse_args(list(argv) if argv is not None else None)
    console = Console()

    cmd = args.command or "summary"
    if cmd == "summary":
        return _cmd_summary(console)
    if cmd == "list":
        return _cmd_list(args, console)
    if cmd == "show":
        return _cmd_show(args.problem_id, console)
    if cmd == "random":
        catalog = IMOCatalog.load()
        pool = catalog.filter(
            geometry_only=bool(args.geometry),
            subtype=args.subtype,
            status="open" if args.open_only else None,
        )
        if not pool:
            console.print("[yellow]No problems match those filters.[/yellow]")
            return 1
        pick = random.choice(pool)
        return _cmd_show(pick.id, console)
    if cmd == "scaffold":
        path = scaffold_solution(args.problem_id, overwrite=bool(args.overwrite))
        console.print(f"[green]Scaffolded solution module:[/green] {path}")
        return 0
    if cmd == "verify":
        return _cmd_verify(args.problem_id, console)
    if cmd == "build-figures":
        paths = render_all_figures()
        console.print(f"[green]Rendered {len(paths)} .euclid-graphic SVG(s):[/green]")
        for path in paths:
            console.print(f"  - {path}")
        return 0
    if cmd == "build-site":
        paths = build_site_docs()
        console.print(
            f"[green]Generated {len(paths)} Sphinx RST page(s) in docsrc/catalog/.[/green]"
        )
        return 0
    parser.print_help()
    return 0


def main() -> None:
    """Console-script entry point."""
    raise SystemExit(run())
