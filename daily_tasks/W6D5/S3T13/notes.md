# W6D5 (S3-T13) — CSS Typography, Positioning & Variables

**Date:** 2026-12-28  
**Cohort:** UST `Batch-Nov-2026-15`, Pod 15  
**Project:** MFG-CP-03 (`production_traceability_lot_genealogy`)  
**Branch:** `faiz_pod15_sprint3` *(workbook pattern: `day30-css-variables / feature/css-theme`)*

## Key Concepts (in simple steps)
1. **Font stacks & typographic hierarchy:** A font stack lists a preferred font plus fallbacks (e.g., `system-ui, -apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif`) for UI prose and a separate monospace stack for UUIDs, lot codes, and endpoints. Pairing `font-size` in `rem`, consistent `line-height` (`1.5` body / `1.25` headings), and `letter-spacing` improves scan speed on shop-floor displays.
2. **CSS Custom Properties (Variables):** Define tokens once on `:root` (for example `--mfg-primary`, `--mfg-bg`, `--mfg-surface`, `--mfg-text`) and read them with `var(--token)`. Changing those values under `[data-bs-theme="dark"]` re-themes the entire app without duplicating layout rules or rewriting Bootstrap components.
3. **Positioning (`static`, `relative`, `sticky`, `absolute`):**
   - `sticky` (`position: sticky; top: 0;`) keeps `<header>` pinned at the top while scrolling, while staying in normal flow until it reaches `top: 0`.
   - `relative` on a card creates a positioning anchor so an `absolute` child badge (`top: -0.7rem; right: 1rem;`) sits cleanly on the card's corner border without shifting surrounding text.
4. **Hover, `:focus-visible`, and transitions:** Transitions (`transition: background-color 180ms ease, ...`) smooth state changes on links and buttons. Pairing them with `@media (prefers-reduced-motion: reduce)` respects operators who disable motion in OS settings, and keeping strong `:focus-visible` outlines preserves keyboard accessibility.
5. **Contrast across both themes:** A color that passes WCAG AA in light mode can fail on a dark background (for example, dark red text or hardcoded Bootstrap `.table-light` headers). Checking token pairs for **both** themes prevents unreadable text after toggling dark mode.

## Doubts Listed & Resolved
- **Why does `position: sticky` sometimes fail to stick?**  
  *Resolved:* Any ancestor with `overflow: hidden` or missing `top` offset breaks sticky behavior. Keeping `<body>` and `<main>` free of `overflow: hidden` and giving `.mfg-header` `top: 0; z-index: 1020;` keeps it pinned below Bootstrap modals (`1055`) and the skip link (`1080`).
- **Why add `scroll-margin-top` when using a sticky header?**  
  *Resolved:* Without `scroll-margin-top: 5.5rem`, jumping via the skip link or anchor links can tuck `#main-content` or section headings underneath the sticky header bar.
- **Why use `[data-bs-theme="dark"]` instead of inventing a separate `.dark-mode` class?**  
  *Resolved:* Bootstrap 5.3 natively switches `.table`, `.form-control`, `.modal-content`, `.alert-*`, and `.list-group-item` when `data-bs-theme="dark"` is set on `<html>`, minimizing custom override CSS.

## Practical MFG-CP-03 Example
- **Sticky header + Theme toggle:** Operators scrolling down a long **Registered Lots** table still see the **MFG-CP-03** header, API badge, and **Dark mode / Light mode** button.
- **Positioned corner badge:** On `lots.html`, the `"UUID Schema"` pill (`position: absolute; top: -0.7rem; right: 1rem;`) anchors to the **Receive New Lot** card (`position: relative;`), keeping the heading completely unobstructed even on narrow screens.
- **Approval-gated Release flow (S3-T15):** In light and dark themes, `.mfg-btn-release` visually distinguishes **Release** (teal) from **Split** (navy) and **Hold** (red), all meeting WCAG AA contrast.

## How This Applies in MFG-CP-03
- **S3-T14:** Defines typography/monospace variables, light & dark themes persisted in `localStorage` via `frontend/js/theme.js`, sticky header with `scroll-margin-top`, positioned corner badges on `index.html` and `lots.html`, and smooth button/link transitions with reduced-motion support.
- **S3-T15:** Completes the lot status lifecycle (`available -> hold -> released`) on the frontend by wiring **Release** buttons to `POST /api/v1/lots/{lot_id}/release` with a required `quality_approval_ref` (max `100` chars) and two-step confirmation modal.