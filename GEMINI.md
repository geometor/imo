# GEOMETOR • `imo` (`geometor/imo`)

International Mathematical Olympiad (1959–present) • Complete problem archive, geometry taxonomy & GEOMETOR exact symbolic practice workbench (succeeding archived `geometor/aimoprize`).

---

## 1. Repository Identity & Scope

- **Organization**: `geometor` (`GEOMETOR`)
- **Package**: `geometor.imo` (`src/geometor/imo/`)
- **Archetype**: `catalog` (Tier 1 Shared `uv` Workspace: `.venv -> ../.venv`)
- **Corpus**: **386 IMO problems** across **64 Olympiads** (`1959–2023`; no IMO held in `1980`), plus **17 official IMO Shortlists** (`2006–2022`).
- **Geometry Track**: **156 geometry-flagged problems** (`140` primary Geometry + `16` combinatorial/lattice geometry hybrids) classified into 7 subtypes (`plane-euclidean`, `construction`, `locus`, `solid-3d`, `geometric-inequality`, `combinatorial-geometry`, `lattice-geometry`), cross-referenced against `IMO-AG-30` (28 problems) and `Newclid` (30+ problems).

---

## 2. Key Datasets & Modules

- `resources/problems.json` — Canonical 386-problem structured archive with audited domains, `is_geometry` flags, `geometry_subtype`, Shortlist codes, benchmark tags, and recommended GEOMETOR toolsets.
- `resources/catalog_manifest.json` — Atomic catalog manifest of all 156 geometry-flagged IMO problems.
- `resources/concordance.json` — Cross-reference between IMO problems, Shortlists (2006–2022), `IMO-AG-30`, `Newclid`, and geometry subtypes.
- `resources/pdfs/exams/` & `resources/pdfs/shortlists/` — Local archival PDFs (git-ignored per `*.pdf`).
- `resources/txt/exams/` & `resources/txt/shortlists/` — Extracted and visually audited text archive (`2011`, `2014`, `2015` verified directly against PDFs; `2016` reconstructed from `IMO2016SL.pdf`).
- `src/geometor/imo/catalog.py` — `IMOProblem`, `IMOCatalog`, filtering (`geometry_only`, `subtype`, `domain`, `decade`, `benchmark`, `status`, `query`), and `assert_no_floats`.
- `src/geometor/imo/workbench.py` — `@imo_solution` decorator, `VerificationReport`, `assert_model_exact`, `verify_solution`, and `scaffold_solution`.
- `src/geometor/imo/render.py` — Canonical `.euclid-graphic` SVG export via `geometor.explorer.render.write_model_svg`.
- `src/geometor/imo/present.py` — Deterministic Sphinx Book Codex generator (`docsrc/catalog/`).
- `src/geometor/imo/solutions/` — Exact symbolic practice solutions (`y1959_p4.py`, `y1959_p5.py`, ...).
- `src/geometor/imo/app.py` — Rich CLI (`imo summary`, `list`, `show`, `random`, `scaffold`, `verify`, `build-figures`, `build-site`).

---

## 3. Practice & Authoring Workflow

1. **Pick a problem**: `imo list --geometry --subtype plane-euclidean --status open` or `imo random --geometry --open-only`.
2. **Scaffold a solution module**: `imo scaffold 1960/4` creates `src/geometor/imo/solutions/y1960_p4.py`.
3. **Author exact symbolic solution** (`geometor-construct` skill):
   - Zero `float` / `sympy.Float` coordinates (`assert_model_exact`).
   - Targeted DAGs (`Model(..., auto_intersect=False)` + explicit `model.intersect(...)` + `model.subconstruction(...)`).
   - Prefer Rational Trigonometry (`quadrance`, `line_spread`, `vertex_spread`, `cross_ratio`) and L2 generic parametric SymPy proofs alongside instantiated `Model` witnesses.
4. **Verify, render & rebuild**:
   - `imo verify` → `imo build-figures` (inspect SVG visually) → `imo build-site` → `publish build`.

---

## 4. Verification Gates (Offline Sandbox Safe)

```bash
/home/phi/PROJECTS/geometor/.venv/bin/python -m pytest
/home/phi/.local/bin/ruff check src tests demos
/home/phi/.local/bin/publish build --repo /home/phi/PROJECTS/geometor/imo
```
