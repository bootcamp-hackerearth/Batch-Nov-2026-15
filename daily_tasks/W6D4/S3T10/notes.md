# W6D4 (S3-T10) — CSS3 Core: Selectors & the Box Model

**Date:** 2026-12-24 (logged 2026-12-27)  
**Cohort:** UST `Batch-Nov-2026-15`, Pod 15  
**Project:** MFG-CP-03 (`production_traceability_lot_genealogy`)  
**Branch:** `faiz_pod15_sprint3` *(workbook pattern: `day29-css-box-model / feature/css-base`)*

## Key Concepts (in simple steps)
1. **CSS Selectors target elements cleanly:** Element selectors (`h2`, `input`) apply baseline styles; class selectors (`.mfg-card`, `.mfg-btn-hold`) style reusable components; attribute and pseudo-class selectors (`input:required`, `.form-control:focus-visible`, `.mfg-btn-hold:disabled`) react to element state without inline styles.
2. **Every element is a 4-layer box:** From inside out, the CSS box model consists of **content**, **padding** (inner breathing room inside the border), **border** (visible frame), and **margin** (outer spacing between neighboring elements).
3. **`box-sizing: border-box` prevents layout overflow:** Under the default `content-box`, adding padding or borders increases an element's rendered width beyond its declared `width`. With `border-box`, declared `width` and `height` include content, padding, and border (margin remains outside), keeping grid columns and form inputs predictable.
4. **Universal selector (`*`) + pseudo-elements:** The `*` selector matches elements of any type, but does not match pseudo-elements like `::before` and `::after` directly. Combining `*, *::before, *::after { box-sizing: border-box; }` covers both elements and generated pseudo-elements.
5. **Scalable spacing with `rem` and visibility with `display`:** `rem` scales relative to the root `<html>` font size (commonly `16px` browser default), respecting user zoom and text-size preferences better than fixed `px`. Toggling `display: none` vs `display: block` cleanly removes or restores alert banners from layout flow.

## Doubts Listed & Resolved
- **Does `box-sizing: border-box` include margin?**  
  *Resolved:* No. Margin is always outside the border box and still adds whitespace between elements.
- **Why does `styles.css` still set `box-sizing: border-box` when Bootstrap 5.3.3 is loaded?**  
  *Resolved:* Bootstrap 5.3 Reboot already sets `box-sizing: border-box` on elements plus `::before`/`::after`, and favors `rem` units for spacing. Repeating it explicitly in `styles.css` makes custom CSS self-documenting if reviewed or tested standalone.
- **Why didn't `margin-bottom` on `.mfg-card` break the 4-card grid on `index.html`?**  
  *Resolved:* Because grid cards use `.h-100`, adding `.row .mfg-card.h-100 { margin-bottom: 0; }` prevents the card's bottom margin from pushing past its column container, while stacked cards on `lots.html` keep `1.5rem` vertical separation.

## Practical MFG-CP-03 Example
On `lots.html`, the **Receive New Lot** section card (`.mfg-card`) uses:
- `padding: 1.25rem` so labels and inputs do not touch the card edge.
- `border: 1px solid var(--mfg-border)` to separate the card visually from `#f4f6f9`.
- `margin-bottom: 1.5rem` to separate the form card from the **Registered Lots** table card.
- `.mfg-alert` (`display: block`) and `.mfg-alert.is-hidden` (`display: none`) to show or hide API success and error banners after `POST /api/v1/lots` and `POST /api/v1/lots/{lot_id}/hold`.

## How This Applies in MFG-CP-03
- **S3-T11:** Explicitly styles headings, required inputs, cards, `rem` spacing, and `.mfg-alert` / `.is-hidden` `display` toggling in `frontend/css/styles.css`.
- **S3-T12:** Styles the new **Hold** action button (`.mfg-btn-hold`) and solid confirmation button (`.mfg-btn-danger-solid`) with WCAG-compliant contrast (`#b02a37` on `#ffffff` and `#ffffff` on `#b02a37`, ~6.5:1) and consistent `:focus-visible` outlines.