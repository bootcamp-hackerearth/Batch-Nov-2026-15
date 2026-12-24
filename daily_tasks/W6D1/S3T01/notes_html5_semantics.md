# W6D1 — HTML5 Document Structure & Semantic Elements (MC-26)

## Core Idea (5-Point Summary)
1. An HTML5 document starts with `<!DOCTYPE html>` (standards mode) and `<html lang="en">` for screen readers and translation tools.
2. `<head>` holds metadata (`<meta charset="UTF-8">`, responsive `<meta name="viewport">`, `<title>`, and stylesheet links), not visible page content.
3. Semantic elements (`<header>`, `<nav>`, `<main>`, `<section>`, `<article>`, `<aside>`, `<footer>`) describe the *role* of each block instead of wrapping everything in `<div>`.
4. Headings (`<h1>`–`<h6>`) form an outline: one `<h1>` per page, no skipped levels (`<h1>` -> `<h2>` -> `<h3>`).
5. Meaningful `alt` text on `<img>` tags, landmark roles, and W3C validation catch structural bugs early and keep pages accessible.

## Key Tags & Attributes
| Tag / Attribute | Purpose |
| --- | --- |
| `<!DOCTYPE html>` | Tells the browser to render in HTML5 standards mode |
| `<meta charset="UTF-8">` | Prevents broken symbols/characters |
| `<meta name="viewport" content="width=device-width, initial-scale=1.0">` | Required for responsive tablet/mobile scaling |
| `<header>` / `<footer>` | Top identity bar and bottom metadata bar |
| `<nav aria-label="...">` | Primary navigation links (labeled when multiple navs exist) |
| `<main>` | Unique primary content of the page (one per document) |
| `<section>` / `<article>` | Grouped topic with a heading / self-contained item |
| `<img src="..." alt="...">` | Embedded image with text alternative for accessibility/failures |

## Why It Matters & Where It Applies in MFG-CP-03
Plant operators and quality engineers use desk monitors and industrial tablets. Semantic landmarks make keyboard navigation and screen-reader jumps reliable, and clean `<header>/<nav>/<main>/<footer>` structure becomes the shared shell reused across every Sprint 3 page (lots, serials, shipments, trace, recall scope).

## Practical MFG-CP-03 Example
On the Production Traceability shell page:
- `<header>` shows the system name (`MFG-CP-03 — Production Traceability & Lot Genealogy`).
- `<nav>` links to Home, Lots, Serials, Shipments, Backward Trace, Forward Trace, and Recall Scope.
- `<main>` holds the module overview cards (and later forms/tables fetching from `/api/v1/*`).
- `<footer>` lists project metadata (`MFG-CP-03`, cohort, TDD version).

## Open Doubts / Review Checks
- Confirm whether Sprint 3 keeps all pages inside `production_traceability_lot_genealogy/frontend/` as static files served via `http.server` (separate from Flask routes).
- Confirm W3C Nu HTML Checker reports 0 errors on both `student_portal.html` and `frontend/index.html`.