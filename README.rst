GEOMETOR • imo
==============

**Visit the Online Archive:** https://geometor.github.io/imo/

**International Mathematical Olympiad (1959–present) • Problem archive, geometry taxonomy & GEOMETOR symbolic solution workbench**

Mission
-------

``geometor/imo`` is part of the `GEOMETOR Digital Library <https://geometor.com>`_. Grounded in *International Mathematical Olympiad* (phi ARCHITECT), it models mathematical structures as atomic, one-item-per-page symbolic constructions in exact ``SymPy`` algebra linked across 2,400 years of geometric works.


Catalogs in This Repository
---------------------------

- `International Mathematical Olympiad <https://geometor.github.io/imo/catalog/>`_ — Exact symbolic Catalog inspired by **phi ARCHITECT** (``docsrc/catalog/``).

Repository Contents
-------------------

- ``docsrc/`` — One-item-per-page mathematical catalog RST pages and theme-adaptive SVG diagrams compiled by `PHOTON publish <https://github.com/photon-platform/publish>`_.
- ``resources/`` — ``catalog_manifest.json``, ``concordance.json``, and structured registries (``persons.json``, ``citations.json``, ``glossary.json``).
- ``src/geometor/imo/`` — Exact ``SymPy`` symbolic catalog generators and algebraic invariant verifiers.


Local Build & Verification
--------------------------

.. code-block:: bash

   publish build
   uv run --no-sync pytest
   ruff check src tests demos

Part of the GEOMETOR Digital Library
------------------------------------

Explore all **Digital Editions** and **Catalogs** at https://geometor.com/books/.

