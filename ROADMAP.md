# Roadmap — `geometor/imo`

## Phase 1 — Archive Import, Geometry Taxonomy & Workbench (`v0.1.0`)

- [x] Initialize `catalog` repository via `clerk init` on Python 3.13 with shared `geometor/.venv`.
- [x] Port all 63 IMO exam PDFs (`1959–2023`, except `2016`) and 17 IMO Shortlists (`2006–2022`) from archived `geometor/aimoprize`.
- [x] Visually repair `2011`, `2014`, and `2015` exam texts against official PDFs and reconstruct `2016` from `IMO2016SL.pdf`.
- [x] Parse and hand-audit all **386 problems** across **64 Olympiads**, flagging **156 geometry problems** across 7 subtypes and cross-referencing `IMO-AG-30` and `Newclid`.
- [x] Build `IMOCatalog`, `@imo_solution` workbench, `geometor.explorer.render` figure pipeline, Rich CLI (`imo`), and Sphinx `:layout: book` codex (`docsrc/catalog/`).
- [x] Author and verify flagship 1st IMO geometry solutions (`1959/4` compass-and-straightedge construction and `1959/5` twin squares, fixed point & locus).

## Phase 2 — Archive Completion & Construction Series

- [ ] Acquire official standalone `2016_eng.pdf`, plus `2024`, `2025`, and `2026` IMO exams and Shortlists.
- [ ] Complete all 5 classic IMO straightedge-and-compass `construction` problems (`1959/4` ✓, `1960/4`, `1961/5`, `1962/5`, `1967/4`) and 3 `locus` problems (`1965/5`, `1986/4`, `1992/4`) in `geometor.model`.
- [ ] Complete the 1959–1969 Plane Euclidean Geometry series with interactive `.euclid-graphic` plates and L2 generic SymPy witnesses.

## Phase 3 — Benchmark Runs & Multi-Toolset Synthesis

- [ ] Solve and compare GEOMETOR exact symbolic proofs across the 28-problem `IMO-AG-30` overlap against AlphaGeometry and Newclid traces (`geometor/codes`).
- [ ] Tackle `solid-3d` IMO problems (21 problems) with `geometor.polyhedra` + 3D SymPy / `ingetrazo`.
- [ ] Expand algebraic, number-theoretic, and combinatorial practice solutions (`sympy`, `sympy.ntheory`, `geometor.seer`).
