# W6D3 Accessibility & Contrast Audit Report

- **Date:** 23-12-2026
- **Task ID:** S3-T08 (Guided Hands-on)
- **Pages Reviewed:** `daily_practice/w6d1_html5_semantics/student_portal.html`, `daily_practice/w6d2_html_forms_tables/registration_and_results.html`, and `frontend/css/styles.css`

## 1. Markup & Keyboard Review (Before / After Checklist)
| Check | Page(s) | Finding / Status |
| :--- | :--- | :--- |
| Document `lang="en"` & `viewport` meta | `W6D1`, `W6D2`, `frontend/` | Present on all pages |
| Single `<h1>` & ordered headings (`h1` -> `h2` -> `h3`) | `W6D1`, `W6D2`, `frontend/` | Verified in HTML source |
| Skip to main content link | `W6D1`, `frontend/` | Present (jumps to `#main-content`); add to `W6D2` if reusing as standalone page |
| Visible `:focus-visible` outline (`3px solid #1d4ed8`) | `W6D1`, `W6D2`, `frontend/` | Added consistently |
| Form `<label for="...">` bindings | `W6D2`, `frontend/lots.html` | Every input/select/textarea paired with a `<label>` |
| Image `alt` text | `W6D1` | Both local SVGs carry descriptive `alt` text plus `width`/`height` |
| Table structure (`<caption>`, `<thead>`, `<tbody>`, `<tfoot>`, `scope`) | `W6D2` | Grouped headers use `scope="colgroup"` and `scope="col"` |
| Repeated table button names | `frontend/js/lots.js` | Fixed with unique `aria-label` values (e.g. `Split lot iron-1`) |
| Dynamic status messages | `frontend/lots.html`, `lots.js` | `#statusAlert` and `#splitSumPreview` use `aria-live="polite"` |

## 2. Verified WCAG 2.1 Color Contrast Ratios
Normal text requires **4.5:1** for **AA** and **7.0:1** for **AAA**.

| Element & Hex Pair | Contrast Ratio | WCAG 2.1 Level |
| :--- | :--- | :--- |
| Header title (`#ffffff` on `#0f172a`) | 17.85:1 | AAA |
| Nav link (`#e2e8f0` on `#0f172a`) | 14.48:1 | AAA |
| Active nav / primary button (`#ffffff` on `#1d4ed8`) | 6.70:1 | AA |
| Body text (`#1f2937` on `#f4f6f9`) | 13.56:1 | AAA |
| Muted text on card (`#4b5563` on `#ffffff`) | 7.56:1 | AAA |
| Muted text on page bg (`#4b5563` on `#f4f6f9`) | 6.98:1 | AA |
| Status badge `available` (`#166534` on `#dcfce7`) | 6.49:1 | AA |
| Status badge `hold` (`#991b1b` on `#fee2e2`) | 6.80:1 | AA |
| Status badge `released` (`#1e40af` on `#dbeafe`) | 7.15:1 | AAA |
| Status badge `consumed` (`#92400e` on `#fef3c7`) | 6.37:1 | AA |
| Status badge `depleted` (`#374151` on `#e5e7eb`) | 8.33:1 | AAA |

Result: **all 11 color pairs pass WCAG 2.1 AA or AAA** with zero failing pairs.

## 3. Manual Keyboard & Lighthouse Verification Steps (Run in Chrome)
1. Serve the repo folder over HTTP so Lighthouse runs cleanly (in PowerShell):
   `python -m http.server 8000`
2. Open `http://127.0.0.1:8000/daily_practice/w6d1_html5_semantics/student_portal.html` and `http://127.0.0.1:8000/daily_practice/w6d2_html_forms_tables/registration_and_results.html`.
3. Press **Tab** from the address bar through every link, input, and button (`Shift+Tab` backward); verify the blue focus ring never disappears and `Escape` closes modals in `frontend/lots.html`.
4. Open **DevTools (`F12`) -> Lighthouse -> Accessibility -> Analyze page load** and save before/after screenshots alongside this report.
