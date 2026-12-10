# Research Library — Quarto website prototype

This branch adds a presentation layer around the existing research repository. Existing research QMD files are read as-is; the catalog builder only reads them and writes generated card fragments under _generated/.

## Five collections

- **Themes** — structural forces and cross-border developments.
- **Countries & Economies** — country, regional and macroeconomic research.
- **Markets** — markets for goods and services in the real economy, such as energy, labour and semiconductors.
- **Firms** — company and business-model research.
- **Assets** — financial instruments and investable asset classes.

Financial instruments belong under **Assets**, not **Markets**. Existing nested folders under Assets are preserved and scanned recursively.

## Automatic discovery

Before each Quarto render, scripts/build_catalog.py recursively scans the five collection folders, skips each collection's index.qmd and empty QMD files, infers a title and short description, and generates collection card fragments. Add a research QMD to the appropriate folder and it will appear on the next build. No per-document registration is required.

Existing QMD files are not rewritten. Markdown fenced blocks labelled md or markdown are rendered as Markdown through the Lua filter.

## Build locally

Install Quarto and Python 3, then run: python scripts/build_catalog.py; python scripts/check_discovery.py; quarto render.

The generated site is written to _site/.

## Prototype status

This is a first review branch, not yet a production deployment. A full Quarto render should be run and the layout reviewed before enabling GitHub Pages deployment.
