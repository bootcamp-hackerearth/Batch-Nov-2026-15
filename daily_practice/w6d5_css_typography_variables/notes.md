# W6D5 Notes — CSS Typography, Positioning & Variables

- **Date:** 28-12-2026
- **Task ID:** S3-T13 (Foundation / Learning)
- **Project:** MFG-CP-03 — Production Traceability & Lot Genealogy

## 1. What It Is (Simple Explanation)
- **Typography** defines readable font stacks, sizes, line height, and weight hierarchy so headings, body text, and IDs scan cleanly.
- **CSS Variables (Custom Properties)** store reusable design values (colors, fonts, spacing, radii) in `:root` so switching themes or updating a brand accent takes one change.
- **Positioning** controls where elements sit on screen (`sticky` headers that stay pinned while scrolling, `relative` containers, and `absolute` corner badges).

## 2. Why It Is Used
- Eliminates hardcoded hex values scattered across rules—switching between light and dark themes only swaps variable definitions under `[data-theme="dark"]`.
- Keeps navigation and primary actions reachable on long tables via `position: sticky`.
- Hover, `:focus-visible`, and `transition` rules give immediate feedback to both mouse and keyboard users.

## 3. Key Properties & Values
- **Font stacks:** `--font-sans: system-ui, -apple-system, "Segoe UI", Roboto, Arial, sans-serif;` and `--font-mono: ui-monospace, "Cascadia Code", Consolas, monospace;`
- **Typography helpers:** `font-size` (`clamp()` / `rem`), `line-height` (`1.5` for body, `1.2` for headings), `font-weight`, `letter-spacing`.
- **Custom properties:** define with `--name: value;` on `:root`, consume with `var(--name)`, override with `[data-theme="dark"] { ... }`.
- **Positioning:**
  - `static` — default normal document flow.
  - `relative` — stays in flow and acts as the anchor for `absolute` children.
  - `absolute` — positioned relative to the nearest positioned ancestor (ideal for corner badges).
  - `sticky` — scrolls normally until hitting `top: 0`, then stays pinned inside its container.
  - `fixed` — pinned to the viewport (used for `#successToast`).
- **Transitions:** `transition: background-color 0.18s ease, transform 0.18s ease, box-shadow 0.18s ease;` paired with `@media (prefers-reduced-motion: reduce)`.

## 4. Five Quick Summary Points (Viva Prep)
1. Always end a font stack with a generic family (`sans-serif`, `monospace`) so browsers fall back gracefully if a font is missing.
2. Put shared colors and spacing in `:root` custom properties; override only changed tokens inside `[data-theme="dark"]`.
3. A `position: sticky` header needs an explicit offset such as `top: 0` plus a `z-index` so scrolled content slides cleanly underneath.
4. Pair `position: relative` on a button or card with `position: absolute` on its badge so the badge never drifts across the page.
5. Respect `prefers-reduced-motion: reduce` when adding transitions or animations so users sensitive to motion stay comfortable.

## 5. How It Applies to MFG-CP-03
In `frontend/css/styles.css`:
- The **Industrial Slate & Teal** palette (`--color-primary: #112236`, `--color-accent: #0f766e`, `--color-bg: #eef2f6`) and `--font-sans` are already stored in `:root` and wired into Bootstrap (`--bs-primary`).
- `#successToast` uses `position: fixed` (`z-index: 1080`) with transitions and a `prefers-reduced-motion` fallback.
- Nav links and buttons define smooth hover transitions plus high-contrast `:focus-visible` outlines.
- Quantity cells use monospace (`font-monospace`) so digits align neatly down the column.

## 6. Doubts Cleared
- **Question:** Why isn't `position: sticky; top: 0;` sticking in some layouts?
  - **Answer:** A parent wrapper with `overflow: hidden` or `overflow: auto` cuts off sticky behavior. Keep the sticky header outside overflow-clipped wrappers, or give it a non-clipped ancestor.