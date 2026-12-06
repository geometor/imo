"""IMO problem catalog, geometry taxonomy, and exact-symbolic validation helpers."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path

__all__ = [
    "CatalogEntrySpec",
    "DOMAIN_LABELS",
    "GEOMETRY_SUBTYPES",
    "IMOCatalog",
    "IMOProblem",
    "assert_no_floats",
    "load_catalog_manifest",
    "normalize_problem_id",
]

_REPO_ROOT = Path(__file__).resolve().parents[3]
_DEFAULT_MANIFEST = _REPO_ROOT / "resources" / "catalog_manifest.json"
_DEFAULT_PROBLEMS = _REPO_ROOT / "resources" / "problems.json"

DOMAIN_LABELS: dict[str, str] = {
    "geometry": "Geometry",
    "algebra": "Algebra",
    "number_theory": "Number Theory",
    "combinatorics": "Combinatorics",
}

DOMAIN_ALIASES: dict[str, str] = {
    "g": "geometry",
    "geo": "geometry",
    "geometry": "geometry",
    "a": "algebra",
    "alg": "algebra",
    "algebra": "algebra",
    "n": "number_theory",
    "nt": "number_theory",
    "number_theory": "number_theory",
    "number-theory": "number_theory",
    "c": "combinatorics",
    "comb": "combinatorics",
    "combinatorics": "combinatorics",
}

GEOMETRY_SUBTYPES: tuple[str, ...] = (
    "plane-euclidean",
    "construction",
    "locus",
    "solid-3d",
    "geometric-inequality",
    "combinatorial-geometry",
    "lattice-geometry",
)


@dataclass(frozen=True, slots=True)
class CatalogEntrySpec:
    """Metadata descriptor for an atomic mathematical catalog entry."""

    id: str
    chapter: str
    title: str
    source_locus: str
    field: str = "exact-symbolic"
    status: str = "open"


@dataclass(frozen=True, slots=True)
class IMOProblem:
    """Structured record for one International Mathematical Olympiad problem."""

    id: str
    slug: str
    year: int
    number: int
    statement: str
    domain: str
    is_geometry: bool
    geometry_subtype: str | None
    shortlist: str | None
    benchmarks: tuple[str, ...]
    toolsets: tuple[str, ...]
    status: str
    pdf: str
    shortlist_pdf: str | None

    @property
    def decade(self) -> str:
        """Return decade bucket label such as ``'1950s'`` or ``'2020s'``."""
        return f"{(self.year // 10) * 10}s"

    @property
    def domain_code(self) -> str:
        """Return single-letter IMO domain code (``G``, ``A``, ``N``, or ``C``)."""
        return {
            "geometry": "G",
            "algebra": "A",
            "number_theory": "N",
            "combinatorics": "C",
        }.get(self.domain, "?")

    @property
    def excerpt(self) -> str:
        """Return compact single-line excerpt of the problem statement."""
        flat = " ".join(self.statement.split())
        if len(flat) <= 110:
            return flat
        return flat[:107].rstrip() + "..."


def normalize_problem_id(raw_id: str | tuple[int, int]) -> str:
    """Normalize an IMO problem identifier into canonical ``YYYY/N`` form.

    Accepts ``'1959/4'``, ``'1959_p4'``, ``'y1959_p4'``, ``'1959-4'``, or ``(1959, 4)``.

    Args:
        raw_id: Raw string or ``(year, number)`` pair.

    Returns:
        Canonical string such as ``'1959/4'``.

    Raises:
        ValueError: If ``raw_id`` cannot be parsed as a year and problem number.
    """
    if isinstance(raw_id, tuple) and len(raw_id) == 2:
        return f"{int(raw_id[0])}/{int(raw_id[1])}"
    text = str(raw_id).strip()
    match = re.match(r"^y?(\d{4})[/_\-pP]+(\d+)$", text)
    if not match:
        msg = f"Invalid IMO problem identifier {raw_id!r}; expected e.g. '1959/4' or '1959_p4'."
        raise ValueError(msg)
    return f"{int(match.group(1))}/{int(match.group(2))}"


def assert_no_floats(expr: object) -> None:
    """Raise ``TypeError`` if ``expr`` is a Python ``float`` or contains ``sympy.Float`` atoms.

    Args:
        expr: Python object or SymPy symbolic expression to inspect.

    Raises:
        TypeError: If any floating-point approximation is present.
    """
    if isinstance(expr, float):
        msg = f"Floating-point value forbidden in exact symbolic catalog: {expr!r}"
        raise TypeError(msg)
    atoms_fn = getattr(expr, "atoms", None)
    if callable(atoms_fn):
        for atom in atoms_fn():
            if atom.__class__.__name__ == "Float":
                msg = f"SymPy Float atom forbidden in exact symbolic catalog: {atom!r}"
                raise TypeError(msg)


def load_catalog_manifest(manifest_path: Path | None = None) -> list[CatalogEntrySpec]:
    """Load atomic catalog entries from ``resources/catalog_manifest.json``.

    Args:
        manifest_path: Optional override path to a catalog manifest JSON file.

    Returns:
        Ordered list of :class:`CatalogEntrySpec` records.
    """
    target = manifest_path or _DEFAULT_MANIFEST
    if not target.is_file():
        return []
    payload = json.loads(target.read_text(encoding="utf-8"))
    entries = payload.get("entries", []) if isinstance(payload, dict) else []
    return [
        CatalogEntrySpec(
            id=str(item["id"]),
            chapter=str(item.get("chapter", "")),
            title=str(item["title"]),
            source_locus=str(item.get("source_locus", "")),
            field=str(item.get("field", "exact-symbolic")),
            status=str(item.get("status", "open")),
        )
        for item in entries
    ]


class IMOCatalog:
    """Queryable archive of International Mathematical Olympiad problems (1959–2023)."""

    def __init__(self, problems: list[IMOProblem]) -> None:
        """Initialize the catalog from ordered :class:`IMOProblem` records.

        Args:
            problems: Ordered list of IMO problems.
        """
        self._problems: tuple[IMOProblem, ...] = tuple(problems)
        self._by_id: dict[str, IMOProblem] = {p.id: p for p in problems}

    @classmethod
    def load(
        cls,
        problems_path: Path | None = None,
        *,
        overlay_solutions: bool = True,
    ) -> IMOCatalog:
        """Load the canonical IMO problem archive from ``resources/problems.json``.

        Args:
            problems_path: Optional override path to a ``problems.json`` file.
            overlay_solutions: When ``True``, dynamically mark problems that have
                registered solutions in :mod:`geometor.imo.solutions` as ``'verified'``.

        Returns:
            Populated :class:`IMOCatalog` instance.
        """
        target = problems_path or _DEFAULT_PROBLEMS
        if not target.is_file():
            return cls([])
        payload = json.loads(target.read_text(encoding="utf-8"))
        raw_items = payload.get("problems", []) if isinstance(payload, dict) else []

        solved_ids: set[str] = set()
        if overlay_solutions:
            from .workbench import all_solutions

            solved_ids = set(all_solutions().keys())

        records: list[IMOProblem] = []
        for item in raw_items:
            pid = str(item["id"])
            status = "verified" if pid in solved_ids else str(item.get("status", "open"))
            records.append(
                IMOProblem(
                    id=pid,
                    slug=str(item["slug"]),
                    year=int(item["year"]),
                    number=int(item["number"]),
                    statement=str(item["statement"]),
                    domain=str(item["domain"]),
                    is_geometry=bool(item["is_geometry"]),
                    geometry_subtype=(
                        str(item["geometry_subtype"])
                        if item.get("geometry_subtype") is not None
                        else None
                    ),
                    shortlist=str(item["shortlist"]) if item.get("shortlist") else None,
                    benchmarks=tuple(str(b) for b in item.get("benchmarks", [])),
                    toolsets=tuple(str(t) for t in item.get("toolsets", [])),
                    status=status,
                    pdf=str(item.get("pdf", "")),
                    shortlist_pdf=(
                        str(item["shortlist_pdf"]) if item.get("shortlist_pdf") else None
                    ),
                )
            )
        return cls(records)

    @property
    def problems(self) -> tuple[IMOProblem, ...]:
        """Return all problems in chronological order."""
        return self._problems

    @property
    def years(self) -> list[int]:
        """Return sorted list of IMO years represented in the archive."""
        return sorted({p.year for p in self._problems})

    def get(self, raw_id: str | tuple[int, int]) -> IMOProblem:
        """Look up one IMO problem by canonical or alternate ID.

        Args:
            raw_id: Problem identifier such as ``'1959/4'`` or ``'1959_p4'``.

        Returns:
            Matching :class:`IMOProblem`.

        Raises:
            KeyError: If no problem matches the normalized identifier.
        """
        pid = normalize_problem_id(raw_id)
        if pid not in self._by_id:
            msg = f"IMO problem {pid!r} not found in archive."
            raise KeyError(msg)
        return self._by_id[pid]

    def filter(
        self,
        *,
        year: int | None = None,
        decade: str | None = None,
        domain: str | None = None,
        geometry_only: bool = False,
        subtype: str | None = None,
        benchmark: str | None = None,
        status: str | None = None,
        query: str | None = None,
    ) -> list[IMOProblem]:
        """Filter the IMO archive by domain, geometry flag, subtype, year, or text.

        Args:
            year: Exact Olympiad year (e.g. ``1959``).
            decade: Decade prefix such as ``'1950s'``, ``'1960'``, or ``'2020s'``.
            domain: Primary domain name or code (``G``, ``A``, ``N``, ``C``).
            geometry_only: If ``True``, include only geometry-flagged problems.
            subtype: Geometry subtype (e.g. ``'plane-euclidean'``, ``'construction'``).
            benchmark: Benchmark membership (e.g. ``'imo_ag_30'``, ``'newclid_imo'``).
            status: Practice status (``'open'`` or ``'verified'``).
            query: Case-insensitive substring search in problem statements and IDs.

        Returns:
            Matching list of :class:`IMOProblem` records in chronological order.
        """
        norm_domain: str | None = None
        if domain:
            norm_domain = DOMAIN_ALIASES.get(domain.strip().lower(), domain.strip().lower())
        norm_decade = f"{decade.strip().rstrip('s')}s" if decade else None
        norm_sub = subtype.strip().lower() if subtype else None
        norm_bm = benchmark.strip().lower() if benchmark else None
        norm_status = status.strip().lower() if status else None
        norm_query = query.strip().lower() if query else None

        results: list[IMOProblem] = []
        for p in self._problems:
            if year is not None and p.year != year:
                continue
            if norm_decade is not None and p.decade != norm_decade:
                continue
            if norm_domain is not None and p.domain != norm_domain:
                continue
            if geometry_only and not p.is_geometry:
                continue
            if norm_sub is not None and (p.geometry_subtype or "").lower() != norm_sub:
                continue
            if norm_bm is not None and norm_bm not in p.benchmarks:
                continue
            if norm_status is not None and p.status.lower() != norm_status:
                continue
            if norm_query is not None:
                haystack = f"{p.id} {p.shortlist or ''} {p.statement}".lower()
                if norm_query not in haystack:
                    continue
            results.append(p)
        return results

    def geometry_problems(self, subtype: str | None = None) -> list[IMOProblem]:
        """Return all geometry-flagged problems, optionally restricted to one subtype.

        Args:
            subtype: Optional geometry subtype filter.

        Returns:
            Chronologically ordered list of geometry-flagged problems.
        """
        return self.filter(geometry_only=True, subtype=subtype)

    def stats(self) -> dict[str, object]:
        """Compute summary statistics across the entire archive.

        Returns:
            Dictionary containing totals, domain counts, geometry subtype breakdown,
            benchmark coverage, and verified solution counts.
        """
        domains: dict[str, int] = {}
        subtypes: dict[str, int] = {}
        benchmarks: dict[str, int] = {}
        statuses: dict[str, int] = {}
        geo_count = 0

        for p in self._problems:
            domains[p.domain] = domains.get(p.domain, 0) + 1
            statuses[p.status] = statuses.get(p.status, 0) + 1
            if p.is_geometry:
                geo_count += 1
                key = p.geometry_subtype or "unspecified"
                subtypes[key] = subtypes.get(key, 0) + 1
            for bm in p.benchmarks:
                benchmarks[bm] = benchmarks.get(bm, 0) + 1

        return {
            "total_problems": len(self._problems),
            "total_years": len(self.years),
            "year_span": (self.years[0], self.years[-1]) if self.years else (0, 0),
            "geometry_flagged": geo_count,
            "domains": domains,
            "geometry_subtypes": subtypes,
            "benchmarks": benchmarks,
            "statuses": statuses,
        }
