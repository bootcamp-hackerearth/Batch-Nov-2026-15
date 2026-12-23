# W6D2 Notes — HTML Forms & Tables

- **Date:** 22-12-2026
- **Task ID:** S3-T04 (Foundation / Learning)
- **Project:** MFG-CP-03 — Production Traceability & Lot Genealogy

## 1. What It Is (Simple Explanation)
- **HTML Forms** collect structured user input (text, numbers, dates, dropdowns) and validate basic rules before sending data to an API.
- **HTML Tables** display structured rows and columns clearly (using grouped headers and footer totals when summarizing numbers).

## 2. Why It Is Used
- Catches obvious input mistakes (like empty required fields or negative quantities) right in the browser before hitting Flask or MySQL.
- Gives users clean, scannable views of records such as lots, serial numbers, and shipments.

## 3. Key Terms & Attributes
- `<label for="id">` + `<input id="id">` — connects the visible label to the input (clicking the label focuses the box and helps screen readers).
- `required` — prevents submitting an empty field.
- `minlength` / `maxlength` — enforces text length bounds.
- `min` / `max` / `step` — limits numeric values (for example, `min="0.001"` and `step="0.001"` for lot KG quantities).
- `pattern` + `title` — enforces a regex format (for example, roll number `^[A-Z]{2}[0-9]{4}$`) and shows a hint on failure.
- `<thead>`, `<tbody>`, `<tfoot>`, `<caption>` — separate table headers, data rows, summary footer, and table title.
- `colspan` / `rowspan` + `scope="col"` / `scope="colgroup"` — group related columns cleanly for readability and assistive tools.

## 4. Five Quick Summary Points (Viva Prep)
1. Always pair every form control with a `<label>` linked via matching `for` and `id` attributes.
2. HTML5 validation improves UX immediately, **but** Flask must still validate every request because browser checks can be bypassed (like via Postman).
3. Choose specific input types (`email`, `number`, `tel`, `date`) so browsers validate format and show suitable mobile keyboards.
4. Use `<caption>`, `<thead>`, `<tbody>`, `<tfoot>`, and `scope` attributes so tables stay meaningful even with grouped headers.
5. In `fetch()` forms, call `event.preventDefault()` on `submit` so the browser sends JSON instead of reloading the page.

## 5. How It Applies to MFG-CP-03
In `frontend/lots.html`:
- The **Receive New Lot** form uses `required`, `minlength`, `min="0.001"`, `step="0.001"`, and `pattern` before submitting JSON with `fetch()` to `POST /api/v1/lots`.
- The **Lots table** uses `<thead class="table-light">`, `scope="col"`, and a live `<tbody>` populated from `GET /api/v1/lots`.

## 6. Doubts Cleared
- **Question:** If HTML5 already checks `min="0.001"`, do we still need `_parse_decimal()` in `lots.py`?
  - **Answer:** Yes. Anyone can send raw JSON via Postman or `curl`, so backend validation with `Decimal` remains mandatory.
