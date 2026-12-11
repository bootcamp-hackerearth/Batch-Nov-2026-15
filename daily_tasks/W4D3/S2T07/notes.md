# S2-T07: CRUD APIs, Validation & CORS — Study Notes

* **Project:** MFG-CP-03 (Production Traceability & Lot Genealogy)
* **Day / Ref:** W4D3 (MC-18, Day 18) — `day18-crud-validation` / `feature/crud-validation`
* **Date:** 10-12-2026

---

## 1. Core Concept in 4 Simple Points

1. **Full CRUD Lifecycle:** A complete REST API supports all four data operations using standard HTTP methods — **C**reate (`POST`), **R**ead (`GET`), **U**pdate (`PUT`/`PATCH`), and **D**elete (`DELETE`).
2. **Input Validation:** APIs should never trust incoming client JSON. Checking required fields, data types, and business rules *before* saving prevents server crashes and bad data in the database.
3. **Centralized JSON Error Handling:** By default, Flask returns HTML pages for `404` or `500` errors. Custom `@app.errorhandler` functions ensure every error comes back as clean, consistent JSON.
4. **CORS (Cross-Origin Resource Sharing):** Browsers block web frontends (e.g., running on `localhost:3000` or `5173`) from calling a Flask API on another port (`localhost:5000`) unless Flask explicitly sends CORS headers allowing that origin.

---

## 2. Key Terms & Flask Building Blocks

| Term / Feature | What It Does |
| :--- | :--- |
| **CRUD Methods** | `POST` (Create), `GET` (Read), `PUT` (full update), `PATCH` (partial update), `DELETE` (remove). |
| **Validation Layer** | Helper functions (or libraries like Marshmallow/Pydantic) that verify required keys, types, positive numbers, and allowed enum values before processing. |
| `@app.errorhandler(404)` | Decorator that catches HTTP errors globally and returns a uniform JSON structure (e.g., `{"error": "Resource not found"}`). |
| `flask-cors` (`CORS(app)`) | Flask extension that automatically adds `Access-Control-Allow-Origin` headers so browser-based frontends can call the API. |
| **Preflight Request (`OPTIONS`)** | An automatic check the browser sends before a `POST`/`PUT`/`DELETE` request to verify that the server permits the cross-origin call. |
| **`204 No Content`** | Standard status code for a successful `DELETE` (or update) when no response body needs to be returned (alternatively `200 OK` with a confirmation message). |

---

## 3. Practical Application in MFG-CP-03

In **MFG-CP-03**, QA engineers need to update a lot's status (e.g., placing a defective batch on `hold` or releasing it) and validate incoming data strictly so invalid states never enter the traceability ledger.

* **Endpoint:** `PATCH /api/v1/lots/<lot_id>`
* **Client sends:**
```json
{
  "status": "hold",
  "reason": "Failed tensile strength inspection"
}
```
* **Validation checks before saving:**
  * Does `lot_id` exist? If not -> return `404 Not Found` via JSON error handler.
  * Is `status` one of `["available", "hold", "released", "consumed"]`? If not -> return `422 Unprocessable Entity`.
  * Is the lot already `consumed`? If yes -> return `409 Conflict` (cannot put an already consumed lot on hold).
* **Why CORS matters here:** When a factory floor web dashboard (running on a separate frontend server) clicks "Place Lot on Hold", `flask-cors` allows the browser to send this `PATCH` request to our Flask backend without getting blocked.

---

## 4. Key Doubts & Clarifications

* **What is the difference between `PUT` and `PATCH`?**
  * `PUT` replaces the *entire* resource (you send all fields). `PATCH` updates only the specific fields you send (like changing just `status` or `quantity`).
* **Why do API requests work in Postman without CORS, but fail in a browser frontend?**
  * CORS is a security rule enforced **by web browsers**, not by Flask or Postman. Postman ignores CORS restrictions, so an API can look fine in Postman and still fail in a browser until `flask-cors` is enabled.
* **Should `DELETE` return `200 OK` or `204 No Content`?**
  * Both are valid REST practices. Return `204 No Content` (with an empty body) if the client only needs confirmation, or `200 OK` with `{"message": "Deleted"}` if you want a readable JSON confirmation in Postman.