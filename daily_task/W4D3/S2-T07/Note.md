
# S2-T07 – CRUD APIs, Validation & CORS

## 1. What is an API?

API stands for Application Programming Interface.

An API allows two applications to communicate with each other.

Example:
A frontend sends a request to the Flask backend to get manufacturing lot details. The backend processes the request and returns a response in JSON format.

## 2. What is CRUD?

CRUD represents four basic operations:

- Create (POST): Add new data.
- Read (GET): Retrieve existing data.
- Update (PUT): Modify existing data.
- Delete (DELETE): Remove existing data.

Example in MFG-CP-03:

- POST /api/v1/lots – Create a new lot.
- GET /api/v1/lots – Retrieve all lots.
- PUT /api/v1/lots/{lot_id} – Update a lot.
- DELETE /api/v1/lots/{lot_id} – Delete a lot, if permitted.

## 3. HTTP Status Codes

Status codes indicate the result of an API request.

- 200 – Request successful.
- 201 – Resource created successfully.
- 400 – Bad request or invalid input.
- 404 – Resource not found.
- 500 – Internal server error.

## 4. Flask Features

Important Flask features used in API development:

- @app.route() – Defines an API endpoint.
- request.get_json() – Reads JSON data from a request.
- jsonify() – Returns a JSON response.
- methods – Specifies allowed HTTP methods.
- @app.errorhandler() – Handles errors.
- abort() – Raises an HTTP error.

## 5. What is Validation?

Validation means checking whether the received data is correct before processing or saving it.

Common validation checks:

- Required fields must be provided.
- Quantity must be a valid number.
- Quantity must be greater than zero.
- Status must contain an allowed value.
- Referenced records must exist.

Example in MFG-CP-03:

If a user tries to create a lot with a negative quantity, the backend should reject the request.

Validation helps prevent incorrect data from entering the database.

## 6. What is Error Handling?

Error handling means managing errors and returning meaningful messages to the client.

Example:

If a requested lot does not exist, the API should return:

- Status code: 404
- Message: Lot not found.

This helps users understand what went wrong.

## 7. What is CORS?

CORS stands for Cross-Origin Resource Sharing.

It allows a backend to specify which frontend origins can access its APIs through a browser.

Example:

Frontend: http://localhost:5001
Backend: http://localhost:5000

These are different origins because their ports are different.

Flask supports CORS using the Flask-CORS package.

Installation:

    python -m pip install Flask-CORS

Example:

    from flask_cors import CORS

    CORS(app, origins=["http://localhost:5001"])

CORS does not replace authentication or authorization.
