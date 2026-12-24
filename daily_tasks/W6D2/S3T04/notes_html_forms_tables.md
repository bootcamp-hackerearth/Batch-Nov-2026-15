# W6D2 — HTML Forms & Tables (MC-27)

## Core Idea (5-Point Summary)
1. `<form>` collects user input using explicit `<label for="id">` pairings tied to each control's `id` — this helps both mouse/touch users and screen readers.
2. Specific input types (`text`, `email`, `number`, `tel`, `date`, `select`, `radio`, `checkbox`) trigger the right keyboard on tablets and enable built-in format checks.
3. Native HTML5 validation attributes (`required`, `minlength`, `maxlength`, `min`, `max`, `step`, `pattern`) catch bad input in the browser before sending an API request; server-side validation is still required because browser checks can be bypassed.
4. Semantic tables separate `<caption>`, `<thead>` (column headers), `<tbody>` (data rows), and `<tfoot>` (totals/summaries). Grouped headers use `colspan`, `rowspan`, `scope="colgroup"`, and `scope="col"`.
5. Combining HTML5 forms with JavaScript `fetch()` lets operators submit JSON payloads to REST endpoints and render structured API responses or validation errors without reloading the page.

## Key Elements & Validation Attributes
| Element / Attribute | Purpose |
| --- | --- |
| `<label for="...">` | Binds visible text to an input control |
| `<fieldset>` / `<legend>` | Groups related controls (such as radio buttons) |
| `<datalist>` | Suggests common values while still allowing free text |
| `required` | Blocks submission when empty |
| `minlength` / `maxlength` | Bounds string character length |
| `min` / `max` / `step` | Bounds numeric values and decimal precision |
| `pattern` + `title` | Regex check on text/tel/email inputs (not valid on `type="number"`) |
| `<thead>` / `<tbody>` / `<tfoot>` | Separates header, data, and summary rows |
| `colspan` / `rowspan` / `scope` | Builds accessible grouped multi-row table headers |

## Why It Matters & Where It Applies in MFG-CP-03
Accurate data capture at goods receipt prevents broken genealogy chains downstream. Every write screen in Sprint 3 (`Lots`, `Serials`, `Shipments`) starts with a validated HTML5 form, and every list/report screen (`Lots`, `Trace`, `Recall Scope`) uses structured semantic tables.

## Practical MFG-CP-03 Example
On `frontend/lots.html` (Goods Receipt):
- `item_id` and `supplier_id` use `type="number" min="1" step="1" required` (matching Sprint 2 MySQL `INT` columns).
- `lot_number` uses `required minlength="2" maxlength="64" pattern="[A-Za-z0-9][A-Za-z0-9\-_]*"`.
- `quantity` uses `type="number" min="0.001" step="0.001" required` (matching `DECIMAL(12,3)`).
- Submitting sends JSON via `fetch()` to `POST /api/v1/lots` and refreshes the Bootstrap lots table from `GET /api/v1/lots`.

## Open Doubts / Review Checks
- `POST /api/v1/lots` returns `409 Conflict` for duplicate `(item_id, supplier_id, lot_number)` in the Sprint 2 API (TDD Sec. 14 lists `422`); front-end error handling covers both codes.
- After `W6D2`, migrate `lot_id` (and confirm `po_id`/`ship_id`/`item_id`/`supplier_id` types) to align with TDD Sec. 13 UUID/TEXT design.
- Confirm W3C Nu HTML Checker shows 0 errors for both `student_registration.html` and `frontend/lots.html`.
