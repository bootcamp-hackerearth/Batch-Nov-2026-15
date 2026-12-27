# W6D3 (MC-28, Day 28) — Accessibility & HTML Review Notes
**Task:** S3-T07 | **Project:** MFG-CP-03 (Production Traceability & Lot Genealogy) | **Date:** 23-12-2026

## 1. Quick Explanation (3–5 Points)
1. **Accessibility (a11y)** means building web pages so operators can use them with a mouse, keyboard only, screen readers, or zoomed-in screens without losing information or getting stuck.
2. **Semantic HTML** uses tags that describe their meaning (`<header>`, `<nav>`, `<main>`, `<section>`, `<label>`, `<table>`, `<th scope="col">`) instead of generic `<div>` blocks, giving browsers and assistive tools a clear page map.
3. **HTML Review** checks structure, heading order (`h1` -> `h2` -> `h3`), form labels, validation hints, table headers, and dynamic status messages before adding more pages.
4. **ARIA attributes** (`aria-label`, `aria-labelledby`, `aria-describedby`, `aria-current`, `aria-live`, `role`) fill gaps where native HTML alone cannot describe a control or live update—native HTML is preferred first.
5. **In MFG-CP-03**, this keeps shop-floor pages (`index.html`, `lots.html`, and upcoming `serials`, `shipments`, `trace`, and `recall` pages) fast to navigate with a keyboard, readable in factory lighting, and clear when errors like duplicate lots or held-lot blocks occur.

## 2. What, Why, and Where in MFG-CP-03
- **What it is:** Writing clean, standard HTML5 and checking WCAG-style fundamentals (keyboard focus, contrast, labels, semantic landmarks, accessible tables, and live error announcements).
- **Why it is used:** Operators on shop-floor terminals often rely on barcode scanners and keyboards rather than mice, and clear error feedback prevents costly mistakes (like shipping a lot on hold or misreading a UUID).
- **Where it applies in MFG-CP-03:**
  - Navigation shell shared across `frontend/index.html`, `frontend/lots.html`, and upcoming Sprint 3 pages (`Serials`, `Shipments`, `Trace`, `Recall Scope`).
  - Data-entry forms (`Receive New Lot`, plus future split, hold/release, consume, serial, and shipment forms).
  - Status badges, alert banners (`#form-alert`, `#table-alert`), and data tables showing UUID `lot_id`s, quantities, and statuses.

## 3. Key Terms, Files & Framework Features Used Today
| Term / Feature | Meaning | Where Used in MFG-CP-03 |
| :--- | :--- | :--- |
| Landmarks | Page regions (`<header>`, `<nav>`, `<main>`, `<section>`, `<article>`, `<footer>`) | `frontend/index.html`, `frontend/lots.html` |
| Skip link | Hidden link that appears on `Tab` to jump past nav (`visually-hidden-focusable`) | Top of both HTML pages (`href="#main-content"`) |
| Heading hierarchy | Logical `<h1>` -> `<h2>` -> `<h3>` outline (no skipped levels) | Page title (`h1`), sections (`h2`), cards (`h3`) |
| Explicit form labels | `<label for="id">` paired with matching `<input id="id">` | All 6 inputs in `frontend/lots.html` |
| `aria-describedby` | Connects helper text below an input so screen readers read it with the field | `#item-id-help`, `#supplier-id-help`, `#lot-number-help`, etc. |
| `aria-current="page"` | Tells assistive tech which nav item is active | `Overview` (`index.html`), `Lots` (`lots.html`) |
| Accessible table | `<caption>`, `<thead>`, and `<th scope="col">` inside `.table-responsive` | Registered Lots table in `frontend/lots.html` |
| Live regions / `role` | Announces dynamic API results (success/error) without page reload | `#form-alert` and `#table-alert` in `frontend/lots.html` |
| Color contrast | Text vs. background ratio (WCAG AA normal text target: `4.5:1`) | `frontend/css/styles.css` CSS variables |
| Bootstrap 5.3 helpers | `visually-hidden`, `visually-hidden-focusable`, `form-label`, `form-text`, `table-responsive` | Loaded via CDN in both HTML pages |

## 4. Practical Example — HTML & Accessibility Review of `frontend/lots.html`
### What is already working well
- `<html lang="en">` and a working skip link jump straight to `<main id="main-content" tabindex="-1">`.
- All 6 inputs have matching `<label for="...">`, `aria-describedby` help text, and HTML5 constraints (`required`, `minlength`, `maxlength`, `pattern`, `min`, `step`, `<datalist>`).
- The Registered Lots table includes `<caption class="visually-hidden">`, `<thead>`, and `<th scope="col">` on every column header.
- Status badges show text (`available`, `hold`, `consumed`, `released`) alongside color, so status is not conveyed by color alone.
- `frontend/js/lots.js` writes cell values with `textContent` (avoids injecting raw HTML/XSS) and disables the submit button (`Saving...`) during `POST /api/v1/lots`.
- Custom color pairs in `frontend/css/styles.css` all meet WCAG AA `4.5:1` for normal text:
  - Header `#ffffff` on `#1b365d` = **12.12:1** | Subtitle `#dbe4f0` on `#1b365d` = **9.45:1**
  - Nav link `#e2e8f0` on `#102442` = **12.59:1** | Disabled nav `#94a3b8` on `#102442` = **6.05:1**
  - Body `#1f2937` on `#ffffff` = **14.68:1** (on `#f4f6f9` = **13.56:1**)
  - Muted `#526071` on `#ffffff` = **6.42:1** (on `#f4f6f9` = **5.93:1**)
  - Card tag `#0f766e` on `#ffffff` = **5.47:1**

### Real review issues spotted (to fix in implementation, not today)
1. **Conflicting live-region attributes (`lots.html`):** `#form-alert` and `#table-alert` use `role="alert" aria-live="polite"`. Because `role="alert"` implies `aria-live="assertive"`, combining both is redundant/conflicting. Better pattern: use `role="status"` + `aria-live="polite"` for success/info messages, or `role="alert"` alone for urgent errors.
2. **Hover-only UUID tooltip (`lots.js`):** `appendUuidCell()` truncates UUIDs to `11111111...0001` and puts the full UUID only in `td.title`. Mouse hover reveals `title`, but keyboard-only and touch/screen-reader users typically cannot read or copy the full 36-character UUID reliably.
3. **Required asterisks (`lots.html`):** `<span class="text-danger">*</span>` has no `aria-hidden="true"` and no legend stating `* means required`. Adding `aria-hidden="true"` avoids awkward screen-reader repetition alongside the `required` attribute.
4. **Placeholder disabled nav links (`index.html`, `lots.html`):** `<a class="nav-link disabled" role="link" aria-disabled="true">` has no `href`, so it is non-focusable placeholder markup; double-check whether `<span>` is preferred until those Sprint 3 pages are built.
5. **Focus ring & badge contrast check pending:** Custom `:focus-visible` rules in `styles.css` only change text `color` (relying on Bootstrap's default focus ring). Bootstrap's badge colors (`text-bg-success`, `text-bg-danger`, `text-bg-info`, `text-bg-secondary`) should also be checked in Chrome DevTools / Lighthouse.

## 5. Doubts / Questions for Pod or Trainer
1. For `#form-alert` in `lots.html`, should we switch dynamically between `role="status"` (success) and `role="alert"` (409/422/network errors), or keep two separate regions?
2. For UUID `lot_id` cells in tables, is a compact **Copy UUID** button or expandable full-UUID row preferred over the `title` tooltip so keyboard users and operators can copy IDs for trace/API calls?
3. When HTML5 validation fails or an API error returns `409`/`422`, should we move keyboard focus to `#form-alert` and keep custom inline error messages (`novalidate` + custom JS) or stick with native browser popups (`reportValidity()`)?
4. Should we run Chrome DevTools **Lighthouse (Accessibility)** on every new Sprint 3 page, and is there a minimum target score for the pod?
5. Should these Day 28 notes live on a new branch (`feature/accessibility` or `day28-accessibility`) or on `faiz_pod15_sprint3`?