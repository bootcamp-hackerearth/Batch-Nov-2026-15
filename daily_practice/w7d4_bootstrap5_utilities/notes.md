# W7D4 Notes — Bootstrap 5 Utilities & Components

- **Date:** 01-01-2027 (worked ahead on 29-12-2026)
- **Task ID:** S3-T25 (Foundation / Learning)
- **Project:** MFG-CP-03 — Production Traceability & Lot Genealogy

## 1. What It Is (Simple Explanation)
- **Bootstrap 5.3** is a responsive CSS/JS component framework providing a 12-column grid, utility classes, ready-made interactive widgets (modals, tabs, collapses, accordions), and built-in color-mode support via `data-bs-theme="dark"`.

## 2. Why It Is Used
- Cuts boilerplate CSS for spacing, alignment, responsive columns, and accessible modals/tabs.
- Ships keyboard and ARIA handling in `bootstrap.bundle.min.js` (focus return, `Escape` to close modals, tab panel switching).
- Pairs cleanly with custom CSS custom properties (`:root` / `[data-theme="dark"]`) so the UI keeps a distinct industrial identity rather than default blue buttons.

## 3. Essential Classes & Components
- **12-column Grid:** `.container` / `.container-fluid` → `.row g-3` → `.col-6 col-md-4 col-xl-3`.
- **Spacing utilities:** `{m|p}{t|b|s|e|x|y}-{0..5}` (e.g., `p-4`, `mb-3`, `px-3`, `py-2`).
- **Flex & Display:** `d-flex`, `d-none`, `flex-wrap`, `justify-content-between`, `align-items-center`, `gap-2`.
- **Tables & Forms:** `.table`, `.table-responsive`, `.form-control`, `.form-select`, `.input-group`.
- **Interactive JS Components:** Modal (`data-bs-toggle="modal"`), Collapse (`data-bs-toggle="collapse"`), Accordion, Nav Tabs (`data-bs-toggle="tab"`).
- **Theme Mode:** `data-bs-theme="light"` or `"dark"` on `<html>` flips Bootstrap's internal form, dropdown, table, and close-button colors automatically.

## 4. Five Quick Summary Points (Viva Prep)
1. Bootstrap's grid divides every `.row` into **12 columns**, and breakpoints (`sm`, `md`, `lg`, `xl`) are mobile-first (`min-width`).
2. `g-3` adds consistent horizontal and vertical gutters between grid columns without manual margins.
3. Include `bootstrap.bundle.min.js` (which bundles Popper) when using modals, dropdowns, tabs, or collapses.
4. Wrapping tables in `.table-responsive` enables horizontal scroll on phones without causing full-page overflow.
5. Overriding `--bs-*` CSS variables inside `:root` and `[data-theme="dark"]` keeps custom branding synchronized with Bootstrap components.

## 5. How It Applies to MFG-CP-03
- **All Live Pages:** `index.html`, `lots.html`, `production-orders.html`, `serials.html`, `shipments.html`, and `trace.html` use Bootstrap 5.3 for navbars, KPI grids (`col-6 col-xl-3`), modals, collapses, tabs, and `.table-responsive`.
- **`S3-T27` (`trace.html`):** Uses Bootstrap Nav Tabs (`Backward Trace` / `Forward Trace`), Collapse (raw JSON inspector), and multi-table responsive panels.

## 6. Doubts Cleared
- **Question:** Why does a custom dark mode still show white modals or invisible close buttons?
  - **Answer:** Bootstrap 5.3 styles built-in close buttons, inputs, and modals from `data-bs-theme`. Always toggle `data-bs-theme` alongside your own `data-theme` attribute.