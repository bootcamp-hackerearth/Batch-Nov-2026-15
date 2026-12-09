
# Flask Basics & HTTP Essentials (S2-T02)

This project is part of the Sprint 2 guided hands-on task. The main purpose was to understand Flask basics and learn how to create and test simple REST APIs.

## What I Implemented

- Installed Flask and created a basic Flask application.
- Created a Hello route to check whether the application is running.
- Implemented a GET API to retrieve all items.
- Implemented a POST API to add new items using JSON.
- Added basic input validation to handle invalid data.
- Used appropriate HTTP status codes such as 200, 201 and 400.
- Tested the APIs using Postman.

## Project Structure

```text
flask-http-lab/
│
├── app.py
├── requirements.txt
├── .gitignore
└── screenshot/
    ├── img1.png
    └── img2.png
```

## Application Code

The following screenshot shows the Flask application with the GET and POST endpoints and input validation.

![Flask Application Code](screenshot/img1.png)

## API Testing

I used Postman to test the GET endpoint.

**Request:**
- Method: GET
- URL: `http://127.0.0.1:5000/api/items`

**Expected Response:**

```json
{
    "items": []
}
```

**Status Code:** 200 OK

![Postman GET Response](screenshot/img2.png)

## How to Run

1. Create a virtual environment:

```bash
python -m venv .venv
```

2. Activate the environment:

```powershell
.venv\Scripts\Activate.ps1
```

3. Install Flask:

```bash
pip install -r requirements.txt
```

4. Run the application:

```bash
flask --app app run
```

5. Open the application:

`http://127.0.0.1:5000/`
