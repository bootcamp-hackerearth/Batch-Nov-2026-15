# Flask HTTP and REST API – Practical Notes

To install Flask, create a Hello World route, implement GET and POST endpoints using JSON, handle HTTP status codes, and test all endpoints using Postman.

## 2. Project Setup

### Step 1: Create Project Folder

Created a project folder named `flask_practice`.

```powershell
mkdir flask_practice
cd flask_practice
```

### Step 2: Create Virtual Environment

Created a Python virtual environment to manage project dependencies separately.

```powershell
python -m venv venv
```

**Note:** My Python environment created a `bin` folder instead of the usual Windows `Scripts` folder.

### Step 3: Activate Virtual Environment

Activated the environment using PowerShell:

```powershell
& ".\venv\bin\Activate.ps1"
```

The `(venv)` prefix confirmed successful activation.

### Step 4: Install Flask

Installed Flask using pip:

```powershell
python -m pip install Flask
```

Verified the installation:

```powershell
python -m flask --version
```

## 3. Git Ignore Configuration

Created a `.gitignore` file to exclude unnecessary files from Git tracking.

**Purpose:** Prevents virtual environments, temporary files, and sensitive configuration files from being pushed to GitHub.

## 4. Flask Application Development

Created `app.py` and imported Flask modules.

```python
from flask import Flask, request, jsonify

app = Flask(__name__)

lots = []
```

### Step 1: Create Hello Route

Created the home route to verify that the Flask server was working.

```python
@app.route("/")
def home():
    return "Hello, Flask!"
```

**Endpoint:** `GET /`

![alt text](screenshots/get.png)

### Step 2: Create GET Endpoint

Implemented an endpoint to retrieve all registered lots.

```python
@app.route("/lots", methods=["GET"])
def get_lots():
    return jsonify(lots), 200
```

**Purpose:** Retrieves all lot records.

**Status Code:** 200 OK

### Step 3: Create POST Endpoint

Implemented an endpoint to create a new lot using JSON input.

```python
@app.route("/lots", methods=["POST"])

**Purpose:** Accepts JSON input, validates the data, and creates a new lot.

**Status Code:** 201 Created

![alt text](screenshots/post.png)

Invalid input returns 400 Bad Request.

![alt text](screenshots/bad_req.png)

### Step 4: Run Flask Application

Started the application using:

```powershell
python app.py
```

Flask server started successfully at:

```text
http://127.0.0.1:5000
```

Debug mode was enabled for development.

## 5. Postman API Testing

Used Postman to test the Flask endpoints.

### Test 1: Hello Route

- Method: GET
- URL: `http://127.0.0.1:5000/`
- Expected Response: `Hello, Flask!`
- Status: 200 OK

### Test 2: GET All Lots

- Method: GET
- URL: `http://127.0.0.1:5000/lots`
- Expected Response:

```json
[]
```

- Status: 200 OK

### Test 3: POST Create Lot

- Method: POST
- URL: `http://127.0.0.1:5000/lots`
- Body: Select Body → raw → JSON

**Request JSON:**

```json
{
    "lot_id": "LOT001",
    "item_id": "WOOD001",
    "quantity": 100
}
```

**Expected Response:**

```json
{
    "message": "Lot created successfully",
    "lot": {
        "lot_id": "LOT001",
        "item_id": "WOOD001",
        "quantity": 100
    }
}
```

- Status: 201 Created

### Test 4: POST Invalid Lot

Sent incomplete JSON data:

```json
{
    "lot_id": "LOT002",
    "item_id": "WOOD002"
}
```
## 6. HTTP Status Codes

| Status Code | Meaning | Usage |
|---|---|---|
| 200 | OK | Successful GET request |
| 201 | Created | Successful POST request |
| 400 | Bad Request | Invalid or missing input |
| 404 | Not Found | Requested resource not found |
| 500 | Internal Server Error | Unexpected server error |
