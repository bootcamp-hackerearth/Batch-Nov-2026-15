# CRUD APIs, Validation & CORS – Personal Notes

## 1. What is CRUD?

CRUD represents the four basic operations performed on data in an application.

| Operation | HTTP Method | Purpose |
|---|---|---|
| Create | POST | Add new data |
| Read | GET | Retrieve existing data |
| Update | PUT / PATCH | Modify existing data |
| Delete | DELETE | Remove data |

### Example: Employee API

Assume we have an employee management system.

**1. CREATE – POST**
- Adds a new employee.
- Receives employee details in the request body.
- Stores the employee in the database.

**2. READ – GET**
- Retrieves employee information.
- Can retrieve all employees or a specific employee using their ID.

**3. UPDATE – PUT / PATCH**
- PUT: Replaces the entire resource.
- PATCH: Updates only selected fields.

**4. DELETE – DELETE**
- Removes an employee using their ID.

### Example API Endpoints

| Endpoint | Method | Action |
|---|---|---|
| `/employees` | GET | Get all employees |
| `/employees/<id>` | GET | Get employee by ID |
| `/employees` | POST | Create employee |
| `/employees/<id>` | PUT | Replace employee |
| `/employees/<id>` | PATCH | Partially update employee |
| `/employees/<id>` | DELETE | Delete employee |

---

## 2. HTTP Status Codes

Status codes tell the client whether an API request was successful.

| Code | Meaning | When to use |
|---|---|---|
| 200 | OK | Successful GET / update |
| 201 | Created | Resource successfully created |
| 204 | No Content | Successful deletion without response body |
| 400 | Bad Request | Invalid request data |
| 401 | Unauthorized | Authentication required or invalid |
| 403 | Forbidden | User lacks permission |
| 404 | Not Found | Requested resource doesn't exist |
| 405 | Method Not Allowed | Unsupported HTTP method |
| 409 | Conflict | Resource conflicts with existing data |
| 500 | Internal Server Error | Unexpected server-side error |

---

## 3. Request and Response in Flask

An API receives a request from the client and sends back a response.

### Reading JSON data

```python
from flask import request, jsonify

@app.route('/employees', methods=['POST'])
def create_employee():

    data = request.get_json()

    name = data.get('name')
    age = data.get('age')

    return jsonify({
        "message": "Employee created",
        "name": name,
        "age": age
    }), 201
```

**Important concepts:**

- `request`: Contains incoming HTTP request information.
- `request.get_json()`: Extracts JSON data from the request body.
- `jsonify()`: Converts Python data into a JSON HTTP response.
- `data.get()`: Retrieves a dictionary value without raising an error if the key is missing.

---

## 4. Validation

Validation means checking incoming data before processing or storing it.

We should never blindly trust data received from the client.

### Common validations

1. Required field validation – Check whether mandatory fields exist.
2. Data type validation – Check whether age is an integer, name is a string, etc.
3. Length validation – Check minimum and maximum character limits.
4. Range validation – Check whether a number falls within an acceptable range.
5. Format validation – Check email addresses, dates, phone numbers, etc.
6. Uniqueness validation – Check whether a value already exists in the database.

### Example: Basic validation in Flask

```python
from flask import request, jsonify

@app.route('/employees', methods=['POST'])
def create_employee():

    data = request.get_json()

    if not data:
        return jsonify({"error": "JSON body required"}), 400

    name = data.get('name')
    age = data.get('age')

    if not name:
        return jsonify({"error": "Name is required"}), 400

    if not isinstance(name, str):
        return jsonify({"error": "Name must be a string"}), 400

    if not isinstance(age, int) or isinstance(age, bool) or age <= 0:
        return jsonify({"error": "Age must be a positive integer"}), 400

    return jsonify({"message": "Employee data is valid"}), 201
```

**Remember:** Validation should happen before database operations.

### Why is validation important?

- Prevents invalid data from entering the database.
- Improves application reliability.
- Prevents unexpected errors.
- Provides meaningful error messages to clients.
- Helps enforce business rules.

---

## 5. What is CORS?

CORS stands for **Cross-Origin Resource Sharing**.

It is a browser security mechanism that controls whether a frontend application can access resources from a different origin.

### What is an Origin?

An origin consists of three parts:

- Protocol (HTTP / HTTPS)
- Domain (localhost, example.com)
- Port (5000, 3000, etc.)

Example:

Frontend: `http://localhost:3000`

Backend: `http://localhost:5000`

These are different origins because their ports are different.

Therefore, the browser may block frontend requests unless the backend allows the frontend origin through CORS.

### How to enable CORS in Flask

First install Flask-CORS:

```bash
pip install flask-cors
```

Then configure it:

```python
from flask import Flask
from flask_cors import CORS

app = Flask(__name__)

CORS(app, resources={
    r"/api/*": {
        "origins": ["http://localhost:3000"]
    }
})
```

This allows requests from the specified frontend origin to matching API routes.

### Important CORS concepts

- **Origin:** Where the request originates.
- **Access-Control-Allow-Origin:** Response header specifying permitted origins.
- **Preflight Request:** Browser sends an OPTIONS request before certain cross-origin requests to check whether the actual request is permitted.
- **Credentials:** Cookies or authentication-related credentials that may be included in cross-origin requests. These require additional CORS configuration.

**Important:** CORS is enforced by browsers. It is not a replacement for authentication or authorization.

---

## 6. Complete API Workflow

A typical API request follows this sequence:

1. Frontend sends an HTTP request.
2. Flask receives the request.
3. Flask reads the incoming JSON data.
4. Validation checks whether the data is correct.
5. Application performs the required CRUD operation.
6. Database stores, retrieves, updates, or deletes data.
7. Flask returns a JSON response with the appropriate HTTP status code.
8. Frontend processes the response.

### Quick Revision

| Concept | Remember |
|---|---|
| CRUD | Create, Read, Update, Delete |
| POST | Create a resource |
| GET | Retrieve a resource |
| PUT | Replace a resource |
| PATCH | Partially update a resource |
| DELETE | Remove a resource |
| Validation | Check incoming data |
| jsonify() | Return JSON response |
| request.get_json() | Read JSON request body |
| CORS | Controls browser cross-origin access |
| Flask-CORS | Flask extension for configuring CORS |

---

## 7. Before Hands-on Practice

Make sure I understand these questions:

1. What is the difference between PUT and PATCH?
2. Why do we validate incoming request data?
3. What is the difference between 200 and 201?
4. Why do we use `request.get_json()`?
5. Why does CORS become necessary when frontend and backend run on different ports?
6. What is a preflight OPTIONS request?
7. Why should validation happen before database operations?

**Goal:** Be able to create Flask endpoints that perform CRUD operations, validate incoming JSON data, return appropriate status codes, and allow requests from an authorized frontend origin.