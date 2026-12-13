# S2-T08 – Student CRUD API Using Flask

## 1. Objective
Developed a REST API to manage student records using Flask and an in-memory list.

## 2. Topics Covered
- Implemented CRUD operations using HTTP methods: POST, GET, PUT, and DELETE.

![alt text](screenshots/image-4.png)

- Created API endpoints to add new students, retrieve all or individual student records, update existing details, and delete records.
- Added input validation for required fields such as name, email, and age to prevent invalid data.
- Implemented JSON error handlers for invalid requests, missing students, unsupported methods, and server errors.
- Configured CORS to allow requests from `http://localhost:5001`.

## 3. Testing
- Tested all CRUD endpoints using Postman.

![alt text](screenshots/image.png)
![alt text](screenshots/image-1.png)
![alt text](screenshots/image-2.png)
![alt text](screenshots/image-3.png)

- Verified successful responses and HTTP status codes.
- Tested failure scenarios such as invalid input, missing fields, and non-existing student IDs.
- Verified CORS response headers.

![alt text](screenshots/image.png)
![alt text](screenshots/image-1.png)
![alt text](screenshots/image-2.png)
![alt text](screenshots/image-3.png)