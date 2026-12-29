# W7D1 (S3-T16) — CSS Flexbox Layouts

**Date:** 2026-12-29  
**Cohort:** UST `Batch-Nov-2026-15`, Pod 15  
**Project:** MFG-CP-03 (`production_traceability_lot_genealogy`)  
**Branch:** `faiz_pod15_sprint3` *(workbook pattern: `day31-flexbox / feature/flexbox-layout`)*

## Key Concepts (in simple steps)
1. **One-dimensional layout with two axes:** Setting `display: flex` on a parent creates a **flex container** whose direct children become **flex items**. `flex-direction` sets the **main axis** (`row` by default, or `column`); the **cross axis** runs perpendicular to it.
2. **Alignment & space distribution:** `justify-content` aligns items along the **main axis** (for example, `space-between` pushes the first item flush left and the last flush right). `align-items` aligns items on the **cross axis** (`center`, `flex-start`, or default `stretch`). Note: `justify-items` is ignored in Flexbox.
3. **Wrapping and clean spacing:** By default (`flex-wrap: nowrap`), items try to stay on one line and shrink. Adding `flex-wrap: wrap` lets overflowing cards move cleanly onto new rows, and `gap` sets row/column gutters *between* items without adding extra outer margin on the container edges.
4. **Proportional sizing (`flex-grow`, `flex-shrink`, `flex-basis`):**
   - `flex-grow` (default `0`) sets an item's share of leftover **positive** free space along the main axis.
   - `flex-shrink` (default `1`) controls how much an item shrinks when items would overflow.
   - `flex-basis` (default `auto`) is the starting size before growing/shrinking happens.
5. **Flexbox vs. CSS Grid:** Flexbox excels at **components and single-axis strips** (navbars, button action groups, card rows, modal footers). CSS Grid (W7D2) handles **two-dimensional page layouts** (rows and columns defined together).

## Doubts Listed & Resolved
- **Why didn't `flex-grow: 2` make my middle column exactly twice as wide as the side columns?**  
  *Resolved:* With default `flex-basis: auto`, `flex-grow` distributes only the *leftover* space after each card's content width is subtracted. Setting `flex-basis: 0` (or shorthand `flex: 1 1 0` vs `flex: 2 1 0`) makes all three share the full container width in a true `1 : 2 : 1` ratio (assuming content fits within each track).
- **When does `align-content` do anything?**  
  *Resolved:* It only packs multiple flex lines along the cross axis, so it requires `flex-wrap: wrap` and at least two wrapped rows.
- **Why add `min-width: 0` on flex items that hold long UUIDs or code?**  
  *Resolved:* Flex items default to `min-width: auto`, which can prevent shrinking below their longest unbroken text and cause horizontal overflow. Setting `min-width: 0` lets text wrap or truncate inside the item.

## Practical MFG-CP-03 Example
On `lots.html` (and the upcoming **Production Orders** page), Flexbox handles:
- Header bar: `d-flex justify-content-between align-items-md-center gap-2` (title left, API badge + theme toggle right).
- Per-row **Actions** cell: `d-flex flex-wrap gap-1` keeping **Split**, **Hold**, and **Release** buttons evenly spaced without wrapping awkwardly.
- Modal footer button rows: `d-flex justify-content-end gap-2`.
- Planned **S3-T18** (`POST /api/v1/production-orders/{po_id}/consume`): action row and confirmation summary rows aligned via Flexbox (`justify-content-between gap-3`).

## How This Applies in MFG-CP-03
- **S3-T17:** Dedicated Flexbox lab (`daily_tasks/W7D1/S3T17/`) demonstrating `justify-content: space-between` navbar, `flex-wrap` + `gap` product cards, and a `1 : 2 : 1` three-column layout with `flex-grow: 2` and `flex-basis: 0`.
- **S3-T18:** Uses Flexbox alignment for the **Production Orders** table controls, consume modal rows, and confirmation status banners while keeping buttons accessible and wrap-safe on smaller shop-floor tablets.