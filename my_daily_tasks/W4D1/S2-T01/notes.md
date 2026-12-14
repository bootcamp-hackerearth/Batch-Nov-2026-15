# Flask Basics & HTTP Essentials

## 1. What is Flask?

- Flask is a lightweight Python web framework.
- Used to build web applications and REST APIs.
- Handles HTTP requests and sends HTTP responses.
- Called a micro-framework because it provides essential features without enforcing a complex structure.

### Why Flask?

In our Production Tracer project:

1. Frontend sends a request.
2. Flask receives the request.
3. Flask processes the request.
4. Flask interacts with the MySQL database if required.
5. Flask sends a response back to the frontend.

**Application flow:**

`Frontend → HTTP Request → Flask Backend → MySQL Database → HTTP Response → Frontend`

---

## 2. What is HTTP?

HTTP stands for **Hypertext Transfer Protocol**.

It is a communication protocol used by clients and servers to exchange information.

- Client: Browser or frontend application.
- Server: Flask backend.
- Request: Message sent by the client.
- Response: Message returned by the server.

Example HTTP request:

```http
GET /api/lots/LOT101 HTTP/1.1
Host: localhost:5000
```

Example JSON response:

```json
{
    "lot_id": "LOT101",
    "item_id": "ITEM01",
    "quantity": 500,
    "status": "Available"
}
```

---

## 3. HTTP Methods

HTTP methods specify what operation the client wants to perform.

| Method | Purpose | Example |
|---|---|---|
| GET | Retrieve data | View lot details |
| POST | Create data | Register a new lot |
| PUT | Replace existing data | Update lot details |
| PATCH | Partially update data | Change lot status |
| DELETE | Delete data | Remove a lot |

### CRUD Operations

- Create → POST
- Read → GET
- Update → PUT / PATCH
- Delete → DELETE

---

## 4. Flask Routes

A route connects a URL to a Python function.

Example:

```python
from flask import Flask

app = Flask(__name__)

@app.route("/")
def home():
    return "Welcome to Production Tracer"

if __name__ == "__main__":
    app.run(debug=True)
```

### Understanding the code

- `Flask(__name__)` → Creates the Flask application.
- `@app.route("/")` → Registers a URL route.
- `home()` → Function executed when the route is accessed.
- `return` → Sends a response to the client.
- `app.run()` → Starts the development server.
- `debug=True` → Enables debugging and automatic reloading during development.

**Important:** `@app.route()` is a decorator that registers a function as a route handler.

### Routes with HTTP methods

```python
@app.route("/lots", methods=["GET"])
def get_lots():
    return "Fetching all lots"

@app.route("/lots", methods=["POST"])
def create_lot():
    return "Creating a new lot"
```

The same URL can handle different HTTP methods.

---

## 5. Dynamic URL Parameters

Used when we need to pass values directly through the URL.

Example:

```python
@app.route("/lots/<lot_id>")
def get_lot(lot_id):
    return f"Lot ID: {lot_id}"
```

URL:

```text
http://localhost:5000/lots/LOT101
```

Output:

```text
Lot ID: LOT101
```

Here, `lot_id` is a dynamic URL parameter.

**Use case:** Retrieve a particular lot using its unique Lot ID.

---

## 6. Query Parameters

Query parameters are additional values passed through the URL after `?`.

Example:

```text
/lots?status=available&unit=kg
```

Flask implementation:

```python
from flask import request

@app.route("/lots")
def get_lots():
    status = request.args.get("status")
    unit = request.args.get("unit")

    return {
        "status": status,
        "