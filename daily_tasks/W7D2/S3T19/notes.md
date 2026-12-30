# W7D2 (S3-T19) — CSS Grid Layouts

**Date:** 2026-12-30  
**Cohort:** UST `Batch-Nov-2026-15`, Pod 15  
**Project:** MFG-CP-03 (`production_traceability_lot_genealogy`)  
**Branch:** `faiz_pod15_sprint3` *(workbook pattern: `day32-css-grid / feature/grid-layout`)*

## Key Concepts (in simple steps)
1. **Two-dimensional layout:** Setting `display: grid` on a container lets you define **both columns and rows** at the same time (`grid-template-columns` and `grid-template-rows`), unlike Flexbox which handles one axis at a time.
2. **Proportional space with `fr`:** A fractional unit (`fr`) shares leftover free space across tracks after fixed sizes and `gap` gutters are subtracted. Writing `grid-template-columns: 1fr 2fr 1fr` splits remaining width in a `1 : 2 : 1` ratio (25% / 50% / 25%).
3. **Named dashboard regions (`grid-template-areas`):** You can map out a page shell visually using strings of area names (`"header header"`, `"sidebar main"`, `"footer footer"`), then assign child landmarks via `grid-area`. Repeated tokens must form a single rectangle (otherwise the declaration is invalid), and `.` marks an empty cell.
4. **Media-query-free wrapping (`repeat(auto-fit, minmax())`):** `grid-template-columns: repeat(auto-fit, minmax(220px, 1fr))` fits as many `>= 220px` tracks as the container allows, then stretches items to fill leftover width. `auto-fit` collapses empty repeated tracks (and their side gutters) to `0px`, whereas `auto-fill` keeps empty tracks reserved.
5. **Grid + Flexbox work together:** CSS Grid handles macro layout (dashboard shell, card galleries, multi-column sections); Flexbox handles micro alignment inside components (navbar links, button groups, badge + title rows, modal footers).

## Doubts Listed & Resolved
- **Why can a wide `<code>` string or UUID stretch a `1fr` column wider than expected?**  
  *Resolved:* Outside `minmax()`, `1fr` implies an automatic minimum (`minmax(auto, 1fr)`). Setting `min-width: 0` on grid items (or using `minmax(0, 1fr)`) allows long text or scrollable tables to stay inside the track instead of causing overflow.
- **When should I pick `auto-fit` vs `auto-fill`?**  
  *Resolved:* Use `auto-fit` when you want cards in a short row to stretch and fill the full container width; use `auto-fill` when you want fixed-width column slots preserved even if the final row is sparse.
- **Can nested cards line up internal rows across siblings?**  
  *Resolved:* Yes — CSS `subgrid` lets a nested grid reuse parent tracks (widely supported in current browsers as of 2026), making card titles, bodies, and footers align horizontally.

## Practical MFG-CP-03 Example
- **Shell layout:** A `header / sidebar / main / footer` dashboard template built with `grid-template-areas` mirrors the **MFG-CP-03** console structure cleanly and stacks into a single column (`1fr`) on mobile screens.
- **Gallery / KPI cards:** `repeat(auto-fit, minmax(220px, 1fr))` arranges traceability stage visuals and summary tiles evenly across desktop, tablet, and mobile viewports without manually writing column breakpoints for each width.

## How This Applies in MFG-CP-03
- **S3-T20:** Standalone CSS Grid lab (`daily_tasks/W7D2/S3T20/`) covering the `1fr 2fr 1fr` three-column layout, a `grid-template-areas` dashboard frame, and a responsive `auto-fit` + `minmax` gallery.
- **S3-T21:** Uses clean grid-aligned form fields inside the upcoming **Serial Tracking** single-page panel (`#view-serials` + `frontend/js/serials.js`) wired to `POST /api/v1/serials` with HTML5 validation attributes and live check-digit feedback.