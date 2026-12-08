:navigation: footer
:order: 60
:nav_title: Modules

=======
Modules
=======

API summary for ``geometor.imo``:

- :mod:`geometor.imo` — Public package interface exporting ``__version__`` and :func:`~geometor.imo.app.run`.
- :mod:`geometor.imo.app` — Command-line parser (:func:`~geometor.imo.app.build_parser`) and entry point (:func:`~geometor.imo.app.main`).
- :mod:`geometor.imo.catalog` — Typed catalog manifest descriptor (:class:`~geometor.imo.catalog.CatalogEntrySpec`), loader (:func:`~geometor.imo.catalog.load_catalog_manifest`), and exact-algebra guard (:func:`~geometor.imo.catalog.assert_no_floats`).
