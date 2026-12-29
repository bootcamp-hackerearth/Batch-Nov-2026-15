# W7D3 Notes — Responsive Web Design & Media Queries

- **Date:** 31-12-2026
- **Task ID:** S3-T22 (Foundation / Learning)
- **Project:** MFG-CP-03 — Production Traceability & Lot Genealogy

## 1. What It Is (Simple Explanation)
- **Responsive Web Design (RWD)** makes one HTML codebase adapt cleanly across phones, tablets, laptops, and wide monitors without horizontal scrolling or microscopic text.
- Built on three pillars: **fluid layouts**, **flexible media**, and **CSS media queries**.

## 2. Mobile-First vs. Desktop-First
- **Mobile-first (`min-width`):** write simple single-column styles first, then enhance at larger widths (`640px`, `768px`, `1024px`, `1280px`). Smaller devices avoid loading/overriding heavy desktop rules.
- **Desktop-first (`max-width`):** starts wide and strips columns down as width decreases (useful occasionally for print or table-to-card overrides).

## 3. Core Tools & Units
- **Viewport meta tag:** `<meta name="viewport" content="width=device-width, initial-scale=1.0">` tells mobile browsers not to zoom out to a fake 980px desktop canvas.
- **Fluid units:** `%`, `fr`, `rem` (relative to root font size), `em`, `vw`/`vh`, and **`clamp(min, preferred, max)`** for smooth typography without step jumps.
- **Flexible media:** `img, svg { max-width: 100%; height: auto; display: block; }` plus `aspect-ratio` and `object-fit: cover;` to prevent stretched images or layout shift.
- **Responsive tables:** either wrap in `overflow-x: auto;` (used by Bootstrap `.table-responsive`) or turn each `<tr>` into a stacked labeled card using `data-label` + `::before` on narrow screens.

## 4. Five Quick Summary Points (Viva Prep)
1. Without the viewport `<meta>` tag, mobile browsers shrink desktop pages down instead of triggering responsive breakpoints.
2. Mobile-first uses **`min-width`** media queries so styles progressively layer upward as screens widen.
3. `clamp(1.25rem, 1rem + 1.5vw, 2.2rem)` scales headings fluidly between safe minimum and maximum sizes.
4. `max-width: 100%; height: auto;` stops images and SVGs from overflowing narrow viewports.
5. On phones, dense data tables stay usable through horizontal scroll containers (`.table-responsive`) or stacked card layouts using CSS `attr(data-label)`.

## 5. How It Applies to MFG-CP-03
- **Full-width shell:** `.app-shell` in `frontend/css/styles.css` uses `clamp(1rem, 2.2vw, 2.25rem)` padding so pages breathe cleanly on phones and wide monitors alike.
- **Bootstrap breakpoints:** Navbar collapses cleanly below `lg` (`992px`), KPI cards switch from 2-up (`col-6`) to 4-up (`col-xl-3`), and tables scroll horizontally inside `.table-responsive` on `lots.html`, `production-orders.html`, `serials.html`, and `shipments.html`.

## 6. Doubts Cleared
- **Question:** When should I use `@media (min-width: ...)` versus `@media (max-width: ...)`?
  - **Answer:** Default to `min-width` for mobile-first layout expansion; reserve `max-width` for targeted narrow-screen tweaks like flipping a table row into a stacked mobile card.