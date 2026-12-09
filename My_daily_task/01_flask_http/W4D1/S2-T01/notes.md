# Flask Basics & HTTP Essentials

## 1. What is Flask?

- Flask is a lightweight Python web framework.
- It is used to build web applications and REST APIs.
- Flask allows users to interact with Python code through URLs instead of a CLI menu.

### Project Example

Current:

```text
1. Create Lot
2. Split Lot
3. Create Shipment
```

Using Flask:

```text
http://localhost:5000/lots
http://localhost:5000/shipments
http://localhost:5000/serials
```

---

## 2. What is an API?

- API (Application Programming Interface) enables communication between systems.
- A client sends a request.
- The server processes it and sends a response.

### Project Example

Request:

```text
Get details of LOT-001
```

Response:

```json
{
  "lot_id": "LOT-001",
  "quantity": 100,
  "status": "available"
}
```

---

## 3. What is HTTP?

- HTTP (HyperText Transfer Protocol) is the communication protocol used between clients and servers.

Flow:

```text
Client → HTTP Request → Server
Client ← HTTP Response ← Server
```

### Project Example

```http
GET /lots/LOT-001
```

Returns details of LOT-001.

---

## 4. HTTP Methods

### GET

Used to retrieve data.

```http
GET /lots/LOT-001
```

Project Example:

Get lot information.

---

### POST

Used to create new data.

```http
POST /lots
```

Project Example:

Create a new lot record.

```json
{
  "lot_number": "BATCH-101",
  "quantity": 100
}
```

---

### PUT

Used to update existing data.

```http
PUT /lots/LOT-001
```

Project Example:

Update lot quantity or status.

---

### DELETE

Used to remove data.

```http
DELETE /lots/LOT-001
```

Project Example:

Delete a lot record.

---

## 5. Routes

- A route maps a URL to a Python function.

Example:

```python
@app.route("/")
def home():
    return "Welcome"
```

### Project Example

```python
@app.route("/lots")
def get_lots():
    return "All Lots"
```

Visiting:

```text
http://localhost:5000/lots
```

executes the function.

---

## 6. Basic Flask Application

```python
from flask import Flask

app = Flask(__name__)

@app.route("/")
def home():
    return "Production Traceability System"

if __name__ == "__main__":
    app.run(debug=True)
```

Output:

```text
Production Traceability System
```

---

## 7. JSON

- JSON (JavaScript Object Notation) is the most common API data format.
- APIs usually send and receive data as JSON.

Example:

```json
{
  "lot_id": "LOT-001",
  "quantity": 100
}
```


## 8. Request and Response

Client Request:

```http
GET /lots/LOT-001
```

Server Response:

```json
{
  "lot_id": "LOT-001",
  "status": "available"
}
```

---

## 9. HTTP Status Codes

| Code | Meaning |
|--------|----------|
| 200 | Success |
| 201 | Created |
| 400 | Bad Request |
| 404 | Not Found |
| 409 | Conflict |
| 500 | Server Error |

### Project Examples

```python
return {"message": "Lot Created"}, 201
```

```python
return {"error": "Lot Not Found"}, 404
```

```python
return {"error": "Cannot ship a lot on hold"}, 409
```

---

## 10. URL Parameters

Example:

```python
@app.route("/lots/<lot_id>")
def get_lot(lot_id):
    return lot_id
```

Request:

```text
/lots/LOT-001
```

Output:

```text
LOT-001
```

---