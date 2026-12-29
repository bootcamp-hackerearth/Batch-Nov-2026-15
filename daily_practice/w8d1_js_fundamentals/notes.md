# W8D1 Notes — JavaScript ES6+ Fundamentals

- **Date:** 05-01-2027 (worked ahead on 29-12-2026)
- **Task ID:** S3-T31 (Foundation / Learning)
- **Project:** MFG-CP-03 — Production Traceability & Lot Genealogy

## 1. What It Is (Simple Explanation)
- **JavaScript (ES6+)** adds client-side logic to HTML/CSS pages—validating inputs before sending HTTP requests, formatting API responses, and updating tables dynamically without full page reloads.

## 2. Core Building Blocks
- **Variables:** prefer `const` (cannot be reassigned) by default, `let` when a value changes; avoid `var` because it is function-scoped and hoisted unexpectedly.
- **Data types & `typeof`:** `string`, `number`, `boolean`, `undefined`, `bigint`, `symbol`, `object` (note: `typeof null === "object"` is a historic JS quirk; check arrays with `Array.isArray()`).
- **Strict equality:** always use `===` and `!==` instead of `==` / `!=` to avoid silent type coercion (`"0" == 0` is `true`, `"0" === 0` is `false`).
- **Arrow functions:** concise function syntax `(score) => ...` used heavily in event listeners and array callbacks.
- **Template literals:** backticks `` `Lot ${lotId}: ${qty} ${unit}` `` support clean string interpolation and multi-line strings.
- **Debugging with breakpoints:** set breakpoints in Chrome DevTools (**Sources** tab) or VS Code to pause execution, inspect variable values, and step line-by-line (`F10` Step Over, `F11` Step Into).

## 3. Five Quick Summary Points (Viva Prep)
1. `const` prevents reassigning the variable reference; use `let` only when reassignment is needed.
2. Always prefer `===` over `==` so types are checked strictly before comparison.
3. `typeof null` returns `"object"` and arrays return `"object"`—use `value === null` and `Array.isArray(value)` to distinguish them.
4. Template literals make dynamic API error banners and table cells cleaner than `+` concatenation.
5. Client-side JS validation improves UX immediately, while Flask API validation remains the authoritative security/data-integrity boundary.

## 4. How It Applies to MFG-CP-03
- **`recall.html` / `recall.js` (`S3-T33`):** Uses `const`/`let`, arrow callbacks, template literals, and `===` checks to validate suspect lot input, classify quarantine risk (`at_risk` / `hold` / `closed`), and build downloadable audit reports.
- **All Live Forms:** `lots.js`, `production-orders.js`, `serials.js`, and `shipments.js` validate whole-number quantities (`>= 1`) and format checks before calling `fetch()`.

## 5. Doubts Cleared
- **Question:** If a `const` object stores lot data, can I still update one of its properties?
  - **Answer:** Yes—`const` locks the variable binding to that object reference, not the object's internal properties.