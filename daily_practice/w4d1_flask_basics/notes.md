# W4D1 – Flask Basics & HTTP Essentials (MC-16)

## Key Summary (5 Points)
1. **What Flask Is:** A lightweight Python WSGI micro-framework used to map URLs to Python functions (`@app.route`) and build REST APIs.
2. **HTTP Methods:** `GET` retrieves resources without changing server state; `POST` submits JSON payloads to create new records.
3. **Request & Response Handling:** `request.get_json(silent=True)` safely parses incoming JSON bodies, and `jsonify()` serializes Python dictionaries into JSON responses with `Content-Type: application/json`.
4. **HTTP Status Codes:** `200 OK` for successful reads, `201 Created` when a new resource is added, `400 Bad Request` for missing/invalid input fields, and `404 Not Found` when an ID does not exist.
5. **Application in MFG-CP-03:** These fundamentals power the REST API endpoints in `MFG-CP-03`, such as `POST /api/v1/lots` (returning `201` on valid receipt or `422` on duplicate lot numbers) and `GET /api/v1/trace/backward` (returning `200` or `404`).