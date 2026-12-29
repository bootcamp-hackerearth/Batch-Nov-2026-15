# W7D1 Notes — CSS Flexbox Layouts

- **Date:** 29-12-2026
- **Task ID:** S3-T16 (Foundation / Learning)
- **Project:** MFG-CP-03 — Production Traceability & Lot Genealogy

## 1. What It Is (Simple Explanation)
- **Flexbox (Flexible Box Layout)** is a **one-dimensional** CSS layout system for arranging items along a single axis: either a **row** (horizontal) or a **column** (vertical).
- You enable it with `display: flex;` on the **parent container**; its direct children become **flex items**.

## 2. Why It Is Used
- Aligns navigation bars, action button rows, and wrapping card grids cleanly without floats or manual pixel math.
- Splits leftover horizontal space proportionally with `flex-grow` and handles narrow screens with `flex-wrap` and `gap`.
- Keeps sibling spacing consistent from one `gap` declaration instead of scattered margins.

## 3. Core Container & Item Properties
- **Axes:**
  - `flex-direction`: `row` (default, left -> right) or `column` (top -> bottom).
  - `justify-content`: aligns items along the **main axis** (`flex-start`, `center`, `flex-end`, `space-between`, `space-around`, `space-evenly`).
  - `align-items`: aligns items along the **cross axis** (`stretch`, `center`, `flex-start`, `flex-end`, `baseline`).
- **Wrapping & spacing:**
  - `flex-wrap: wrap;` lets items move onto the next row when space runs out.
  - `gap: 1rem;` sets uniform spacing between rows and columns.
- **Item sizing (`flex` shorthand = `flex-grow flex-shrink flex-basis`):**
  - `flex-grow`: share of remaining free space (e.g., `1 : 2 : 1` for a double-width middle column).
  - `flex-shrink`: controls whether an item shrinks when the container narrows.
  - `flex-basis`: starting size before free space is divided (`0` gives exact ratio widths; `240px` sets a card wrap breakpoint).
  - `align-self`: overrides `align-items` for a single child.
  - `min-width: 0;`: stops long IDs or unbroken strings from pushing a flex column wider than its share.

## 4. Five Quick Summary Points (Viva Prep)
1. Flexbox is **1D** (one row or column at a time); CSS Grid (W7D2) is **2D** (rows and columns together).
2. `justify-content` follows the **main axis** and `align-items` follows the **cross axis** — they swap when `flex-direction: column`.
3. For a true **1 : 2 : 1** three-column row, pair `flex-grow` with `flex-basis: 0` (`flex: 1 1 0` and `flex: 2 1 0`) so differing text lengths do not skew widths.
4. Combine `flex-wrap: wrap` with `flex: 1 1 240px` and `gap` for responsive card grids without extra media queries.
5. `justify-content: space-between` pushes the brand logo to the left and navigation links/controls to the right inside a navbar.

## 5. How It Applies to MFG-CP-03
- **Headers & Toolbars:** `.page-title-bar`, `.panel-header-bar`, and `.toolbar-controls` use Flexbox (`justify-content: space-between`, `flex-wrap: wrap`) to align titles, search, status filters, and sort controls.
- **Row Actions & Chips:** `.actions-group` in `lots.html` uses `inline-flex` with `gap` for `Split`, `Hold`, and `Release` buttons, and `production-orders.html` (`S3-T18`) wraps persisted consumed-lot chips with Flexbox.
- **Consume Modal Lines:** `.consume-line-card` headers align line labels and Remove buttons with Flexbox.

## 6. Doubts Cleared
- **Question:** Why didn't `flex-grow: 2` make the middle card twice as wide as the side cards?
  - **Answer:** With default `flex-basis: auto`, browsers reserve each card's content width first and split only the leftover space in a `1:2:1` ratio. Setting `flex-basis: 0` divides the full row width `1:2:1`.