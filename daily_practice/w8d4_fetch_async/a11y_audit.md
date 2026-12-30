# W8D4 Audit — Responsive Layout, Colour Contrast & Keyboard Access (S3-T42)

- **Date:** 08-01-2027 (worked ahead on 30-12-2026)
- **Scope:** `frontend/` (`index.html`, `lots.html`, `production-orders.html`, `serials.html`, `shipments.html`, `trace.html`, `recall.html`)

## 1. Business Rule JS Validation Summary (R-01 to R-04)
| Rule | Frontend Enforcement | Backend Enforcement | Status |
|---|---|---|---|
| `R-01` | Whole-number guards + exact split sum validation in `lots.js`, `production-orders.js`, `shipments.js` | `422` exact Decimal checks in `lots.py`, `production_orders.py`, `shipments.py` | Verified |
| `R-02` | Hold status visually badged; held lots grouped cleanly & blocked with clear `409` banner | `409 Conflict` across consume, split, merge, serialize, and ship | Verified |
| `R-03` | Server `422` error surfaced clearly on duplicate `(item_id, supplier_id, lot_number)` | `UniqueConstraint` + `422` in `lots.py` | Verified |
| `R-04` | Read-only trace & recall views; no edit/delete mutation controls on genealogy links | Append-only `genealogy_link` rows (`dev_lot_delete.py` kept strictly for dev test cleanup) | Verified |

## 2. Responsive Layout Check
- All 7 pages use `<meta name="viewport" content="width=device-width, initial-scale=1.0">`.
- Navbars collapse cleanly below `992px` (`navbar-expand-lg`).
- KPI cards scale `col-6` (mobile) → `col-xl-3` (desktop).
- All data tables are wrapped inside `.table-responsive` to prevent full-page horizontal overflow at `375px`, `768px`, and `1280px`.

## 3. Colour Contrast (WCAG 2.1 AA)
- Both Light and Dark themes sync via `data-theme` and `data-bs-theme`.
- Status pills, link-type badges, customer pills, and exposure banners were verified at `>= 4.5:1` contrast (most `7:1`–`12:1` AAA).

## 4. Keyboard & Screen-Reader Access
- Skip link (`Skip to main content`) present across all 7 pages.
- Form controls paired with explicit `<label for="...">` or `visually-hidden` labels.
- Live status banners use `role="status"` and `aria-live="polite"`.
- Modals, tabs, and collapses use Bootstrap 5 accessible focus & `Escape` handling.