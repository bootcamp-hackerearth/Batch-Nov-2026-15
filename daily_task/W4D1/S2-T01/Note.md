# W4D1 – Flask Basics & HTTP Essentials

**Project:** MFG-CP-03 – Manufacturing Traceability System  
**Sprint:** Sprint 2  
**Week:** Week 4  
**Day:** Day 1  
**Task ID:** S2-T01  
**Date:** 07-12-2026  
**Branch:** `day16-flask-basics` / `feature/first-endpoints`

---

# 1. Introduction

Today we are learning **Flask Basics and HTTP Essentials**.

In our existing Manufacturing Traceability project, we have Python functions that perform operations such as:

- Creating raw material lots.
- Splitting existing lots.
- Creating production orders.
- Consuming raw materials.
- Registering finished product serial numbers.
- Creating shipments.
- Performing backward and forward traceability.

Currently, we interact with the application through a Python terminal interface.

Using Flask, we can expose these functionalities through HTTP endpoints so that other applications, browsers, or frontend systems can communicate with our Python application.

# 2. What is Flask?

Flask is a lightweight Python web framework used to build web applications and REST APIs.

In simple words:

Flask acts as a connection between a client (browser or frontend application) and our Python backend code.

**Why do we use Flask?**

1. To create web applications using Python.
2. To build REST APIs.
3. To receive requests from frontend applications.
4. To process requests using Python functions.
5. To return responses in formats such as JSON.

**Example:**

Instead of calling a Python function directly to retrieve all manufacturing lots, we can create an API endpoint:

`GET /lots`

A frontend application can call this endpoint and receive the list of lots.

# 3. What is HTTP?

HTTP stands for **Hypertext Transfer Protocol**.

It is a communication protocol that allows clients and servers to exchange information.

In simple words:

HTTP defines how a client sends a request to a server and how the server sends a response back.

**Example:**

1. A frontend application requests manufacturing lot details.
2. The Flask server receives the request.
3. Flask calls the appropriate Python function.
4. The function retrieves the lot information.
5. Flask sends the result back to the frontend.

# 4. Understanding Client and Server

**Client:**
- Sends requests to the server.
- Can be a browser, mobile application, or frontend application.
- Requests data or asks the server to perform an operation.

**Server:**
- Receives client requests.
- Processes the requested operation.
- Sends responses back to the client.

**Example in MFG-CP-03:**

The frontend requests details about lot `STEEL-100`.

The Flask backend receives the request, retrieves the lot details from the traceability system, and returns the information.

# 5. How HTTP Communication Works

The basic communication flow is:

1. Client sends an HTTP request.
2. Flask receives the request.
3. Flask identifies the appropriate route.
4. The corresponding Python function executes.
5. Flask generates an HTTP response.
6. Client receives the response.

**Flow diagram:**

Client → HTTP Request → Flask Server → Python Function → HTTP Response → Client

# 6. What is an API?

API stands for **Application Programming Interface**.

An API allows two different software applications to communicate with each other.

In our project, Flask APIs will allow a frontend application to communicate with the manufacturing traceability backend.

**Example:**

`GET /lots`

This API can return all available manufacturing lots.

`GET /lots/STEEL-100`

This API can return information about a particular lot.

# 7. What is a Flask Route?

A route defines the URL at which a particular function should execute.

In Flask, we use the `@app.route()` decorator to define routes.

**Example:**

```python
from flask import Flask

app = Flask(__name__)

@app.route("/")
def home():
    return "Manufacturing Traceability API"

if __name__ == "__main__":
    app.run(debug=True)
```

**Explanation:**

- `from flask import Flask`: Imports Flask.
- `app = Flask(__name__)`: Creates a Flask application.
- `@app.route("/")`: Defines the home URL.
- `def home()`: Function that executes when the home URL is requested.
- `return`: Sends a response to the client.
- `app.run(debug=True)`: Starts the development server with debugging enabled.

When we run this application, Flask starts a local development server.

We can access it through:

`http://127.0.0.1:5000/`

# 8. Understanding HTTP Methods

HTTP methods specify what operation the client wants the server to perform.

The four important methods are:

| Method | Purpose | MFG-CP-03 Example |
|---|---|---|
| GET | Retrieve information | Get all manufacturing lots |
| POST | Create new information | Create a new lot |
| PUT | Update existing information | Update lot details |
| DELETE | Remove information | Delete a lot, if permitted |

**GET Example:**

```python
@app.route("/lots", methods=["GET"])
def get_lots():
    return {"message": "List of manufacturing lots"}
```

**POST Example:**

```python
@app.route("/lots", methods=["POST"])
def create_lot():
    return {"message": "Lot created"}
```

Note: These are introductory examples. The POST example does not yet create an actual lot in the traceability system.

# 9. What is JSON?

JSON stands for **JavaScript Object Notation**.

It is a lightweight data format commonly used to exchange information between frontend and backend applications.

Example JSON:

```json
{
    "lot_id": "LOT-101",
    "item_id": "STEEL",
    "quantity": 100,
    "unit": "kg",
    "supplier_id": "SUPPLIER-A"
}
```

In our project, JSON can be used to send manufacturing lot details from the frontend to Flask.

Flask can also return JSON responses containing lot information.

# 10. Understanding Request and Response

**Request:**

A request is a message sent by the client to the server.

It can contain:
- HTTP method.
- URL.
- Headers.
- Request body (when required).

**Response:**

A response is the message returned by the server to the client.

It can contain:
- Status code.
- Headers.
- Response body.

Example:

Client request:

`GET /lots/STEEL-100`

Server response:

```json
{
    "lot_id": "STEEL-100",
    "quantity": 40,
    "unit": "kg",
    "status": "available"
}
```

The above is an illustrative response based on our project's demo data.

# 11. Important HTTP Status Codes

HTTP status codes indicate the result of a request.

| Status Code | Meaning | Example |
|---|---|---|
| 200 | OK | Successfully retrieved lot details |
| 201 | Created | Successfully created a new lot |
| 400 | Bad Request | Invalid input data |
| 401 | Unauthorized | Authentication is required |
| 403 | Forbidden | User does not have permission |
| 404 | Not Found | Requested lot does not exist |
| 500 | Internal Server Error | Unexpected server-side error |

**Important:** 

- 2xx indicates success.
- 4xx indicates a client-side request problem.
- 5xx indicates a server-side problem.

# 12. Understanding Dynamic Routes

Dynamic routes allow us to pass values through URLs.

Example:

```python
@app.route("/lots/<lot_id>")
def get_lot(lot_id):
    return {"lot_id": lot_id}
```

Here, `lot_id` is a dynamic value.

If we visit:

`http://127.0.0.1:5000/lots/STEEL-100`

The function receives:

`lot_id = "STEEL-100"`

**Application in MFG-CP-03:**

We can use dynamic routes to retrieve a particular manufacturing lot, production order, or finished product serial number.

# 13. Understanding Flask Request Data

Flask provides the `request` object to access incoming request information.

Example:

```python
from flask import Flask, request

app = Flask(__name__)

@app.route("/lots", methods=["POST"])
def create_lot():

    data = request.get_json()

    lot_id = data.get("lot_id")
    quantity = data.get("quantity")

    return {
        "lot_id": lot_id,
        "quantity": quantity
    }
```

**Explanation:**

- `request`: Represents the incoming HTTP request.
- `request.get_json()`: Reads JSON data sent by the client.
- `data.get("lot_id")`: Retrieves the lot ID.
- `data.get("quantity")`: Retrieves the quantity.

This is a basic demonstration. A real endpoint should also validate input and call the appropriate business logic.

# 14. Important Flask Terms

| Term | Meaning |
|---|---|
| Flask | Lightweight Python web framework |
| Application | Main Flask application instance |
| Route | URL connected to a Python function |
| View Function | Function that handles a request |
| Decorator | Adds functionality to an existing function |
| Request | Incoming message from the client |
| Response | Message returned by the server |
| Endpoint | Addressable API operation |
| JSON | Data format used for exchanging information |
| HTTP Method | Defines the type of operation |
| Status Code | Indicates the result of an HTTP request |

# 15. Practical Application in MFG-CP-03

Our existing Manufacturing Traceability System contains business logic for managing lots, production, serial numbers, shipments, and traceability.

Flask will provide an HTTP interface to access these operations.

**Possible API endpoints:**

| HTTP Method | Endpoint | Purpose |
|---|---|---|
| GET | `/lots` | Retrieve all lots |
| GET | `/lots/<lot_id>` | Retrieve a particular lot |
| POST | `/lots` | Create a new lot |
| POST | `/lots/<lot_id>/split` | Split an existing lot |
| GET | `/serials/<serial_id>` | Retrieve serial details |
| GET | `/trace/backward/<serial_id>` | Perform backward traceability |
| GET | `/trace/forward/<lot_id>` | Perform forward traceability |

These are proposed API examples for learning and implementation, not confirmation that all these endpoints already exist.

**Example project flow:**

1. A user sends a request to retrieve lot information.
2. Flask receives the HTTP request.
3. Flask calls the appropriate function from the traceability application.
4. The traceability logic retrieves the required information.
5. Flask converts the result into a suitable HTTP response.
6. The frontend receives the lot information in JSON format.

# 16. Difference Between Existing Application and Flask API

| Existing Application | Flask API |
|---|---|
| Interacts through terminal input | Interacts through HTTP requests |
| User enters menu options | Client calls API endpoints |
| Python functions execute directly | Flask routes call Python functions |
| Results are displayed in terminal | Results are returned as HTTP responses |
| Mainly terminal-based interaction | Can communicate with frontend applications |

**Important:** Flask does not replace our existing business logic. It provides another way to access that logic.

# 17. Hands-on Practice

Before implementing actual project endpoints, practice the following tasks.

1. Install Flask.
2. Create a Python file named `app.py`.
3. Create a Flask application.
4. Create a home route.
5. Create a GET endpoint to retrieve manufacturing lots.
6. Create a dynamic route to retrieve a particular lot.
7. Create a POST endpoint that accepts JSON data.
8. Test the endpoints using a browser or Postman.

**Installation command:**

```bash
pip install flask
```

**Run the application:**

```bash
python app.py
```

**Test URL:**

`http://127.0.0.1:5000/`

For GET and POST requests, we can use Postman or another API testing tool.

# 18. Quick Revision Questions

1. What is Flask?
2. Why do we use Flask in Python?
3. What is HTTP?
4. What is the difference between a client and a server?
5. What is an API?
6. What is a Flask route?
7. What is the purpose of `@app.route()`?
8. What is the difference between GET and POST?
9. What is JSON?
10. What is the purpose of the Flask `request` object?
11. What is the difference between HTTP status codes 200 and 201?
12. What is a dynamic route?
13. How can Flask communicate with our existing MFG-CP-03 business logic?

# 19. Key Takeaways

1. Flask is a lightweight Python framework used to build web applications and APIs.
2. HTTP allows clients and servers to communicate.
3. Routes connect URLs to Python functions.
4. GET, POST, PUT, and DELETE are important HTTP methods.
5. JSON is commonly used to exchange information between applications.
6. HTTP status codes indicate whether a request was successful or encountered an error.
7. Flask can expose our existing MFG-CP-03 manufacturing traceability functionality through APIs.

# 20. Conclusion

Today's learning focused on understanding Flask fundamentals and HTTP communication.

The main objective is to understand how a client communicates with a Python backend using HTTP requests and responses.

In MFG-CP-03, Flask will help us expose existing manufacturing traceability functionalities as APIs, making it possible for frontend applications and other clients to interact with our backend.

**Learning Goal:** Understand the fundamentals clearly before starting hands-on API implementation.

---

**Sprint 2 | Week 4 | Day 1 | Flask Basics & HTTP Essentials**