# S2-T05 – Flask App Factory & Blueprint

## Topics Covered
- Created Flask app package using `create_app()`.
- Created Students Blueprint under `/api/students`.
- Added configuration classes (Development, Testing, Production).
- Used environment variables with `.env`.
- Tested API endpoints using Postman.

## Run Application

```powershell
python run.py
```

## Postman Testing

### 1. Get All Students
GET `/api/students/`

![Get all students](screenshots/get.png)

### 2. Get Student by ID
GET `/api/students/1`

![Get student](screenshots/get1.png)

### 3. Student Not Found
GET `/api/students/99`

Expected: `404 Not Found`

![Not found](screenshots/notfound.png)

## Conclusion
Successfully created a Flask app using the application factory pattern, registered a Students Blueprint, configured environment settings, and tested API endpoints.

