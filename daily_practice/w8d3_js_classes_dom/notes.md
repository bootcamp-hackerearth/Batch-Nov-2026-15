# W8D3 Notes — ES6 Classes, Modules & DOM Manipulation

- **Date:** 07-01-2027 (worked ahead on 30-12-2026)
- **Task ID:** S3-T37 (Foundation / Learning)
- **Project:** MFG-CP-03 — Production Traceability & Lot Genealogy

## 1. What It Is (Simple Explanation)
- **ES6 Classes** bundle data (properties) and behavior (methods) into a reusable blueprint (`class Task { ... }`).
- **ES Modules (`import` / `export`)** split JavaScript into small, focused files so code stays maintainable without polluting the global scope.
- **DOM Manipulation & Event Delegation** update HTML elements dynamically and attach a single click listener to a parent list (`<ul>`) instead of one listener per row.

## 2. Core Concepts
- **Classes:** `constructor()` initializes instance properties; methods live on the prototype (e.g., `toggle()`).
- **Modules:** use `export class Task {}` in `task.js` and `import { Task } from "./task.js";` in `app.js`, loaded with `<script type="module" src="app.js"></script>`.
- **Local server requirement:** ES modules require HTTP (`python -m http.server 8000`), not `file://`, due to browser CORS rules.
- **Event delegation:** listen on the parent `<ul>`, then inspect `event.target.closest("[data-action]")` and `event.target.closest("li[data-id]")` so newly added items work automatically with zero extra listeners.
- **Debouncing:** wraps an `input` handler with `setTimeout` + `clearTimeout` so filtering/API searches wait `300 ms` after the user stops typing before running.

## 3. Five Quick Summary Points (Viva Prep)
1. ES modules are strictly scoped and deferred automatically; they must be served over `http://` instead of `file://`.
2. Named exports (`export class Task`) are imported with braces (`import { Task } from "./task.js"`).
3. Event delegation uses **event bubbling**, reducing memory usage and handling dynamically created DOM rows cleanly.
4. `debounce(fn, 300)` cancels any pending timer on each keystroke so expensive DOM updates or `fetch()` calls run once after typing pauses.
5. Prefer `textContent` over `innerHTML` when inserting user input to prevent XSS.

## 4. How It Applies to MFG-CP-03
- **`frontend/js/trace.js` & `frontend/js/trace-forward.js` (`S3-T39`):** Both genealogy link filter inputs now use a **300 ms debounce** helper before re-rendering the links table.
- **All Live Tables:** Buttons and modals already use dynamic DOM creation (`document.createElement` + `textContent`) for safe rendering.

## 5. Doubts Cleared
- **Question:** Why does `<script type="module">` fail when double-clicking `index.html` directly?
  - **Answer:** Browsers block ES module imports from `file://` origins for security. Serve the folder with `python -m http.server 8000` (which you already run for `frontend/`).