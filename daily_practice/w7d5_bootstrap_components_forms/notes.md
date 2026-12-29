# W7D5 Notes — Bootstrap 5 Forms, Validation, Components & Week 7 Checkpoint

- **Date:** 02-01-2027 (worked ahead on 29-12-2026)
- **Task ID:** S3-T28 (Foundation / Learning)
- **Project:** MFG-CP-03 — Production Traceability & Lot Genealogy

## 1. What It Covers
- **Form Validation (`novalidate` + `.needs-validation` + `.was-validated`):** replaces abrupt browser tooltips with consistent inline `.valid-feedback` and `.invalid-feedback` messages styled in both Light and Dark themes.
- **Feedback & Status Components:** `.toast` (non-blocking notifications), `.progress` / `.progress-bar` (completion tracking), `.dropdown` (contextual actions), and `.spinner-border` (loading feedback).

## 2. Why It Matters
- Operators see clear, field-level hints next to invalid inputs without losing entered values.
- Progress bars and toast alerts communicate workflow state without blocking clicks via native `alert()`.
- Consolidates every Week 7 layout skill (Flexbox, Grid, Responsive Media Queries, Bootstrap 5) ahead of Week 8 (`Recall Scope` + polish + viva review).

## 3. Core Patterns
- **Custom validation flow:** add `novalidate` on `<form>`, call `form.checkValidity()` on `submit`, block submission when invalid, and add `was-validated`.
- **Toast JS:** `bootstrap.Toast.getOrCreateInstance(el, { delay: 3000 }).show()`.
- **Progress bars:** include `role="progressbar"`, `aria-valuenow`, `aria-valuemin="0"`, and `aria-valuemax="100"` for screen readers.
- **Dropdowns:** pair `data-bs-toggle="dropdown"` with `aria-expanded="false"` and wrap in `.dropdown` / `.btn-group`.

## 4. Week 7 Checkpoint Status (S3-T30)
| Day | Practice Topic | Live MFG-CP-03 Page / Action |
|---|---|---|
| W7D1 | Flexbox (`S3-T16`–`S3-T17`) | `production-orders.html` — Consume Lots (`S3-T18`) |
| W7D2 | CSS Grid (`S3-T19`–`S3-T20`) | `serials.html` — R-08 Serial Registration (`S3-T21`) |
| W7D3 | Responsive Media Queries (`S3-T22`–`S3-T23`) | `shipments.html` — Dispatch & View Lines (`S3-T24`) |
| W7D4 | Bootstrap 5 Utilities (`S3-T25`–`S3-T26`) | `trace.html` — Backward Trace (`S3-T27`) |
| W7D5 | Bootstrap 5 Forms & Components (`S3-T28`–`S3-T29`) | `trace.html` — Forward Trace (`S3-T30`) |

## 5. Doubts Cleared
- **Question:** Why add `novalidate` to a form if I still have `required` and `pattern` attributes?
  - **Answer:** `novalidate` suppresses the browser's default popup tooltip so Bootstrap's `.invalid-feedback` messages render uniformly—while HTML5 rules (`required`, `min`, `pattern`) are still evaluated by `form.checkValidity()`.