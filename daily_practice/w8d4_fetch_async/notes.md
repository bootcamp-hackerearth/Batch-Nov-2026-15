# W8D4 Notes — Asynchronous JavaScript & fetch()

- **Date:** 08-01-2027 (worked ahead on 30-12-2026)
- **Task ID:** S3-T40 (Foundation / Learning)
- **Project:** MFG-CP-03 — Production Traceability & Lot Genealogy

## 1. What It Is (Simple Explanation)
- **Asynchronous JS** lets the browser start slow work (like calling a Flask API over HTTP) without freezing buttons, inputs, or scrolling.
- **`fetch()`** returns a **Promise** representing the eventual HTTP response.

## 2. Core Concepts
- **Promise states:** `pending` → `fulfilled` (resolved) or `rejected` (failed).
- **Promise chaining:** `.then(step1).then(step2).catch(handleError)`.
- **`async` / `await`:** cleaner syntax over Promises that reads top-to-bottom; wrap in `try { ... } catch (err) { ... }` to handle network errors.
- **Important `fetch()` gotcha:** `fetch()` only rejects on **network failure** — HTTP `400`, `404`, `409`, and `422` still resolve with `response.ok === false`! Always check `if (!res.ok)` before treating data as success.
- **JSON POST:** set `method: "POST"`, `headers: { "Content-Type": "application/json" }`, and `body: JSON.stringify(payload)`.

## 3. Five Quick Summary Points (Viva Prep)
1. A Promise moves from `pending` to either `fulfilled` or `rejected` and never changes state again.
2. `async/await` is syntactic sugar over Promises, making sequential API calls and error handling easier to read.
3. Always check `res.ok` after `await fetch(...)` because `4xx`/`5xx` HTTP responses do **not** throw automatically.
4. Use `Promise.all([...])` to load independent endpoints in parallel (faster initial page load).
5. Always show friendly API error messages on the page instead of failing silently in DevTools Console.

## 4. How It Applies to MFG-CP-03
- **`frontend/js/config.js`:** Wraps `fetch()` in `apiRequest()` returning `{ ok, status, data }` cleanly for every page.
- **`frontend/js/dashboard.js`:** Uses `Promise.all()` to fetch `/health`, `/lots`, `/production-orders`, `/serials`, and `/trace/links` in parallel.
- **`frontend/js/lots.js` (`S3-T42`):** Pre-validates `R-01`, `R-02`, and **`R-03`** (`lot_number` unique per `item_id` + `supplier_id`) before calling `POST /api/v1/lots`.

## 5. Doubts Cleared
- **Question:** Why didn't `catch (err)` run when Flask returned `422 Unprocessable Entity`?
  - **Answer:** Because the server responded successfully over the network. Only network dropouts, DNS errors, or CORS blocks reject `fetch()` — check `res.ok` for HTTP status errors.