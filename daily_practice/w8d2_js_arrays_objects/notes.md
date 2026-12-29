# W8D2 Notes — Arrays, Objects, Destructuring & Array Methods

- **Date:** 06-01-2027 (worked ahead on 29-12-2026)
- **Task ID:** S3-T34 (Foundation / Learning)
- **Project:** MFG-CP-03 — Production Traceability & Lot Genealogy

## 1. What It Is (Simple Explanation)
- Modern ES6+ provides concise syntax for unpacking data (**destructuring**), combining objects/arrays (**spread `...`**), safely reading nested or missing values (**`?.`** and **`??`**), and transforming lists without manual `for` loops (**`filter`**, **`map`**, **`reduce`**, **`find`**, **`sort`**).

## 2. Core Operators & Methods
- **Destructuring:** `const { lot_id, quantity, status } = lot;` unpacks object properties into variables.
- **Spread merging:** `const merged = { ...base, ...updates };` creates a shallow copy with later keys overriding earlier ones (non-mutating).
- **`map()`:** transforms every item into a new array of the same length.
- **`filter()`:** returns a new array keeping only items that pass a condition.
- **`reduce()`:** folds an array into a single value—a sum, average, or status-count object (`{ available: 4, hold: 1 }`).
- **`find()`:** returns the first matching element (or `undefined`).
- **`sort()`:** mutates the array in place—always clone first (`[...arr].sort((a, b) => b.avg - a.avg)`) when preserving the original order matters.
- **Optional chaining (`?.`) & Nullish coalescing (`??`):** `student.grades?.js ?? 0` returns `0` only when the left side is `null` or `undefined` (preserving a legitimate score of `0`, unlike `||`).

## 3. Five Quick Summary Points (Viva Prep)
1. Always copy with `[...arr]` before calling `.sort()` so the original API array isn't mutated unexpectedly.
2. Prefer `??` over `||` for numeric defaults because `0 || 10` incorrectly turns `0` into `10`, whereas `0 ?? 10` keeps `0`.
3. `reduce()` is ideal for aggregating API rows into `{ status: count }` summary objects for dashboard KPI cards.
4. `map()` transforms items 1-to-1; `filter()` selects a subset; `find()` grabs the first single match.
5. Object destructuring inside function parameters (`({ lot_id, unit }) => ...`) keeps render helpers short and readable.

## 4. How It Applies to MFG-CP-03
- **`frontend/index.html` & `frontend/js/dashboard.js` (`S3-T36`):** Uses `countByKey()` (`reduce`), `?.` / `??`, `[...lots].sort()`, destructuring, and `map`/`filter` to render live status/type breakdown cards across `lot`, `production_order`, `serial`, and `genealogy_link`.
- **Recall & Trace UIs:** Use `filter()`, `reduce()`, `Set`, and `?.` to classify quarantine risk, group consumed lots by unit, and filter genealogy links cleanly.

## 5. Doubts Cleared
- **Question:** Why did `[...lots].sort()` prevent bugs compared to `lots.sort()`?
  - **Answer:** `.sort()` rearranges the original array in place; copying first with `[...lots]` keeps cached data stable across multiple views and cards.