# W4D3 – CRUD APIs, Validation & CORS (MC-18)

## Key Summary (5 Points)
1. **Full REST CRUD:** Maps database operations to HTTP methods—`POST` (Create -> `201`), `GET` (Read -> `200`), `PUT` (Update -> `200`), and `DELETE` (Delete -> `200`).
2. **Input Validation:** Verifies JSON payloads before mutating data (checking required fields, non-empty strings, and valid email format) and rejects bad input with `400 Bad Request`.
3. **Custom JSON Error Handlers:** Using `@app.errorhandler(400)`, `@app.errorhandler(404)`, and `@app.errorhandler(405)` ensures the API always returns clean JSON error objects instead of HTML error pages.
4. **CORS (Cross-Origin Resource Sharing):** Browsers block frontend apps on another port (such as `http://localhost:5001`) from calling our API (`http://127.0.0.1:5000`) unless `flask-cors` explicitly allows that origin.
5. **Application in MFG-CP-03:** In `MFG-CP-03`, validation and JSON error handlers enforce business rules (`409` when consuming a lot on hold, `422` when split quantities do not match or serial check digits fail), while CORS allows the Sprint 3/4 frontend on port `5001` to call the API.
