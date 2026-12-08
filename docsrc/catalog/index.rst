:navigation: header
:order: 1
:type: book
:nav_title: IMO Archive
:breadcrumb_title: IMO Archive
:layout: book
:book_title: International Mathematical Olympiad
:kicker: GEOMETOR Practice Workbench · 1959–2023
:card_image: _static/figures/y1959_p5.svg
:featured: true
:excerpt: Complete 1959–2023 archive of 386 International Mathematical Olympiad problems with taxonomy, 156 geometry problems, and exact symbolic workbenches.
:media_style: vector

.. _imo-catalog:

===================================
International Mathematical Olympiad
===================================

.. rubric:: Complete Problem Archive (1959–2023), Geometry Taxonomy & Symbolic Workbench

This codex archives **386 problems** across **64 International Mathematical Olympiads** (1959–2023; no IMO was held in 1980), ported from the archived ``geometor/aimoprize`` collection alongside official IMO Shortlists (2006–2022) and cross-referenced against ``IMO-AG-30`` and ``Newclid``.

**156 problems are flagged as Geometry** (``140`` primary Geometry plus ``16`` combinatorial/lattice geometry hybrids) and routed to exact symbolic GEOMETOR toolsets (``geometor.model``, ``geometor.explorer``, ``geometor.wildberger``, ``geometor.elements``, ``geometor.polyhedra``, and ``SymPy``).

Corpus Overview
---------------

.. list-table::
   :header-rows: 1
   :widths: 35 15 50

   * - Metric
     - Count
     - Notes
   * - Total IMO Problems
     - **386**
     - 64 Olympiads (1959–2023; 1960 & 1962 have 7 problems)
   * - **Geometry-Flagged Problems**
     - **156**
     - 140 primary G + hybrid combinatorial/lattice geometry
   * - Algebra (Primary)
     - 91
     - Functional equations, inequalities, polynomials, sequences
   * - Number Theory (Primary)
     - 80
     - Divisibility, primes, Diophantine equations, lattice theory
   * - Combinatorics (Primary)
     - 75
     - Graphs, invariants, games, colorings, point configurations
   * - ``IMO-AG-30`` Benchmark Overlap
     - 28
     - Cross-referenced with AlphaGeometry (2000–2022)
   * - ``Newclid`` Dataset Overlap
     - 30
     - Cross-referenced with Newclid formal geometry benchmarks
   * - Verified Symbolic Solutions
     - **2**
     - Float-free ``geometor.model`` + SymPy proofs passing ``pytest``

Sections
--------

.. toctree::
   :maxdepth: 2

   geometry/index
   solutions/index
   years/index
