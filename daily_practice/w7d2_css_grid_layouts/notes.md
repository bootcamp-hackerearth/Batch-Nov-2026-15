# W7D2 Notes — CSS Grid Layouts

- **Date:** 30-12-2026
- **Task ID:** S3-T19 (Foundation / Learning)
- **Project:** MFG-CP-03 — Production Traceability & Lot Genealogy

## 1. What It Is (Simple Explanation)
- **CSS Grid** is a **two-dimensional (2D)** layout system that controls **both rows and columns** at the same time.
- Turn it on with `display: grid;` on the parent container; define horizontal/vertical tracks using `grid-template-columns` and `grid-template-rows`.

## 2. Grid vs. Flexbox (When to Use Each)
- **Grid (2D page macro-layout):** overall dashboard shells (`header`, `sidebar`, `main`, `footer`), multi-column KPI strips, and card matrices where rows and columns line up strictly.
- **Flexbox (1D component micro-layout):** inside each Grid cell—navbars, card header badge pairs, button groups, and footer rows.
- **Best pattern:** nest Flexbox *inside* Grid items rather than choosing only one.

## 3. Core Properties & Units
- **`fr` unit (fractional unit):** divides leftover space across columns (e.g., `grid-template-columns: 220px 1fr 280px;` gives a fixed sidebar, flexible center, and side panel).
- **`repeat(auto-fit, minmax(220px, 1fr))`:** creates responsive card columns that auto-wrap without needing extra media queries.
- **`grid-template-areas`:** names layout regions visually in CSS and assigns children via `grid-area: header;`.
- **Spanning:** `grid-column: span 2;` or `grid-column: 1 / -1;` lets a featured card or banner stretch across multiple tracks.
- **`gap`:** adds consistent gutters between rows and columns (`gap: 1rem;`).
- **Mobile-first breakpoints (`min-width`):** start with a single-column stacked layout, then layer up at `640px`, `768px`, `1024px`, and `1280px`.

## 4. Five Quick Summary Points (Viva Prep)
1. Grid manages **2D** layouts (rows and columns simultaneously); Flexbox handles **1D** alignment (one row or column).
2. `fr` shares remaining space cleanly without overflow math, unlike adding fixed `%` widths plus `gap`.
3. `repeat(auto-fit, minmax(220px, 1fr))` automatically wraps cards when viewport width drops below track minimums.
4. `grid-template-areas` lets mobile-first media queries reorder page regions cleanly without duplicating HTML.
5. `min-width: 0;` on a grid item stops wide tables or long serial numbers from stretching the column beyond `1fr`.

## 5. How It Applies to MFG-CP-03
- **Dashboard Pipeline:** `.pipeline-grid` in `index.html` uses `repeat(auto-fit, minmax(190px, 1fr))` to display the 5 genealogy stages cleanly across screen widths.
- **Upcoming Recall & Trace Pages:** Grid macro-layout organizes summary KPI panels, filter controls, and backward/forward trace sections, while Flexbox aligns buttons and status chips inside each card.

## 6. Doubts Cleared
- **Question:** What is the difference between `auto-fit` and `auto-fill` inside `repeat()`?
  - **Answer:** `auto-fit` collapses empty tracks so existing cards expand to fill the row; `auto-fill` keeps empty invisible tracks reserved so cards stay at their minimum track width.