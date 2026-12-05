# MusicScope AI — UI/UX Overhaul

## Scope

This release refreshes the Streamlit presentation layer while preserving existing research and data contracts.

## Design changes

- Dark-Navy scientific analytics palette with consistent surface, border, spacing, and typography tokens.
- Responsive main content width and mobile spacing.
- Stronger page-title hierarchy and shared research-workspace eyebrow.
- More consistent styling for KPI cards, metrics, charts, tables, tabs, expanders, and buttons.
- Reduced-motion support for users who prefer fewer interface animations.
- Sidebar navigation grouped by user task; detailed provenance metrics moved into a collapsible section.
- Home page organized into four workspaces: data exploration, statistics and research, ML lab, and music intelligence/reports.
- Dynamic status labels and page-header text are HTML-escaped before rendering.

## Preserved invariants

- No changes to backend services, model training, dataset files, API integrations, or data schemas.
- No Spotify API or Spotify-derived features introduced.
- MTG-Jamendo real-audio status remains BLOCKED until the official archive is verified.
- Synthetic data remains explicitly identified as synthetic and limited to UI/algorithm testing.
- Existing Streamlit page routes and source-of-truth KPI functions remain in use.

## Local QA checklist

After syncing this branch:

1. Run `python -m pytest`.
2. Start the app with `streamlit run app.py`.
3. Check the home page at desktop width and a narrow/mobile viewport.
4. Open each of the 14 pages from the grouped sidebar and verify the active page link.
5. Confirm the global status banner and synthetic-data warnings remain visible where applicable.
6. Confirm the data governance expander does not obscure navigation and all page links resolve.
7. Check tables, Plotly charts, file upload, downloads, and report export controls.

Browser-based visual QA is intentionally left as a local verification step; this change does not claim it has already been performed.
