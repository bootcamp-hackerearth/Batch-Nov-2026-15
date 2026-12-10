# CRUD APIs, Validation & CORS

## 1. CRUD Operations

CRUD represents the four basic operations used to manage data in an API.

- **Create (POST):** Add new data.
- **Read (GET):** Retrieve existing data.
- **Update (PUT/PATCH):** Modify existing data.
- **Delete (DELETE):** Remove data.

## 2. API Validation

Validation ensures that the data received from the client is correct before processing it.

- Check required fields.
- Validate data types and formats.
- Prevent empty or invalid values.
- Return appropriate HTTP status codes.

**Common status codes:**
- `200` – OK
- `201` – Created
- `400` – Bad Request
- `404` – Not Found
- `422` – Validation Error
- `500` – Internal Server Error

## 3. CORS (Cross-Origin Resource Sharing)

- CORS is a browser security mechanism.
- It controls requests made between different origins (domains, ports, or protocols).
- It allows a frontend application to access a backend API from another origin.
- In Flask, CORS can be enabled using the `Flask-CORS` package.

Example:

```python
from flask_cors import CORS

CORS(app)
```

## 4. Key Takeaways

- CRUD APIs help perform basic database operations.
- Validation ensures data accuracy and consistency.
- CORS allows controlled communication between frontend and backend applications.
- Proper HTTP status codes help communicate API responses.
