# S2-T01: Flask Basics & HTTP Essentials — Study Notes

* **Project:** MFG-CP-03 (Production Traceability & Lot Genealogy)
* **Day / Ref:** W4D1 (Day 16) — `day16-flask-basics` / `feature/first-endpoints`
* **Date:** 07-12-2026

---

## 1. Core Concept in 4 Simple Points

1. **What Flask is:** A lightweight Python web framework that turns Python functions into web endpoints (URLs) that listen for requests over HTTP.
2. **Why we use it:** In Sprint 1, our traceability engine only ran in a local terminal (`menu.py`). Flask exposes that same business logic over a network so Postman, web browsers, or other factory systems can interact with it.
3. **How HTTP works:** Every interaction is a **Request -> Response** cycle. A client (like Postman) sends a request with a **URL**, an **HTTP Method**, and an optional **JSON body**. Flask processes it and sends back a **JSON response** plus a numeric **Status Code**.
4. **Why JSON:** JSON (JavaScript Object Notation) is the universal text format for APIs—it maps directly to Python dictionaries and lists.

---

## 2. Key Terms & Flask Building Blocks

| Term / Feature | What It Does |
| :--- | :--- |
| `app = Flask(__name__)` | Creates the Flask application instance that receives incoming HTTP requests. |
| `@app.route("/path", methods=[...])` | Decorator that binds a URL path and allowed HTTP methods to a Python function (Flask also supports shortcuts like `@app.get()` and `@app.post()`). |
| **HTTP Methods** | `GET` (read data), `POST` (create data), `PUT`/`PATCH` (update data), `DELETE` (remove data). |
| `request.get_json()` | Reads the JSON payload sent in the body of a `POST`/`PUT` request as a Python dictionary (requires `Content-Type: application/json`). |
| `jsonify(data)` | Converts a Python dictionary/list into a proper HTTP JSON response with the `Content-Type: application/json` header. |
| `flask run` | CLI command that starts the local development server (default: `http://127.0.0.1:5000`). |

### Essential HTTP Status Codes

* **`200 OK`:** Request succeeded (standard for `GET` requests).
* **`201 Created`:** New resource successfully created (standard for `POST` requests).
* **`400 Bad Request`:** Malformed request or missing required JSON body.
* **`404 Not Found`:** Requested Lot ID, Serial Number, or Production Order does not exist.
* **`409 Conflict`:** Action violates current resource state (e.g., trying to consume or ship a lot on QA hold).
* **`422 Unprocessable Entity`:** Valid JSON syntax, but fails a business rule (e.g., duplicate `lot_number`, bad split sum, or invalid check digit).

---

## 3. Practical Application in MFG-CP-03

Instead of typing inputs into the terminal for Option 2 (*Receive New Raw Material Lot*), Sprint 2 exposes a REST endpoint: **`POST /api/v1/lots`**.

* **Client sends (`POST /api/v1/lots`):**
```json
{
  "item_id": "STEEL-01",
  "supplier_id": "SUP-A",
  "lot_number": "BATCH-101",
  "quantity": 100.0,
  "unit": "kg"
}
```
* **Flask responds (`201 Created`):** Returns the newly saved lot record with its generated `lot_id` and default `"status": "available"`.
* **If submitted again (`422 Unprocessable Entity`):** Our R-03 uniqueness rule catches the duplicate `(item_id, supplier_id, lot_number)` and returns a clean JSON error message instead of crashing.

---

## 4. Key Doubts & Clarifications

* **When should I return `400` vs. `422` vs. `409`?**
  * Use `400` when the request itself is broken (e.g., invalid JSON).
  * Use `422` when the JSON is readable, but a value breaks a validation rule (negative quantity, wrong check digit, duplicate batch).
  * Use `409` when the data is valid, but the object's current state blocks the action (e.g., lot is on `hold` or already `consumed`).
* **Why do we test with Postman instead of a browser?**
  * A browser address bar can only send simple `GET` requests. Postman lets us send `POST`/`PUT`/`DELETE` requests with custom JSON bodies, inspect exact status codes, and save reusable test collections for reviews.