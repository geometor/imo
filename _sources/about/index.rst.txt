:navigation: header
:order: 20
:nav_title: About

=====
About
=====

.. rubric:: Extracting Historical Semantic Knowledge & Repurposing It for Exact Symbolic Reasoning

About This Edition
------------------

International Mathematical Olympiad (1959–present) • Problem archive, geometry taxonomy & GEOMETOR symbolic solution workbench

Exact symbolic Catalog and cross-corpus concordance inspired by *International Mathematical Olympiad* (phi ARCHITECT), structured under :ref:`imo-catalog` with scholarly apparatus in :ref:`persons`, :ref:`sources`, and :ref:`bibliography`.


The GEOMETOR Mission
--------------------

The GEOMETOR project, directed by **phi ARCHITECT**, is dedicated to the systematic recovery, exact formalization, and dynamic re-expression of foundational geometric and philosophical knowledge:

- **Extracting Historical Semantic Knowledge**: Recovering the deductive structure of classical geometric, axiomatic, and philosophical works—elevating verbatim primary prose, primary-source folio scans (``publish folio``), and calibrated ``.euclid-graphic`` diagrams into addressable semantic graphs.
- **Exact Symbolic Grounding (``geometor.model``)**: Anchoring geometric constructions in 100% exact symbolic algebra (``SymPy``) and Rational Trigonometry invariants over closed-form radical fields.
- **Repurposing Knowledge Across Mediums**: Deploying extracted structures across multi-track **Digital Editions**, EPUB 3 volumes, computable canons, interactive SVG laboratories, and visual broadcasts.

Sources, Provenance & Repository Architecture
---------------------------------------------

- **Python Package**: ``src/geometor/imo/`` (Python 3.13)
- **Mathematical Catalog**: ``docsrc/catalog/`` (``:layout: book``)
- **Manifest & Concordance**: ``resources/catalog_manifest.json``, ``resources/concordance.json``
- **Automated Verification**: ``tests/`` (``pytest`` + ``ruff``) and ``docsrc/`` (``publish build``)
