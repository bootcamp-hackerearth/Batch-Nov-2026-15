# Lot Management

- Flask application setup.
- REST API concepts.
- HTTP methods: GET and POST.
- Handling JSON requests and responses.
- Input validation and error handling.
- Database integration using SQLAlchemy.
- Creating and retrieving lot records.
- Implementing lot splitting functionality.

## 1. API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/v1/lots` | Create a new lot |
| GET | `/api/v1/lots` | Retrieve all lots |
| POST | `/api/v1/lots/<lot_id>/split` | Split an existing lot |

## 2. Lot Creation
- Accept lot details through JSON.
- Validate required fields.
- Validate quantity and measurement units.
- Check for duplicate lot records.
- Save valid records in the database.
- Return HTTP 201 when a lot is created successfully.

![alt text](screenshots/image.png)

## 3. View Lots
- Retrieve all lot records from the database.
- Convert database records into JSON responses.
- Use the GET method to view the stored lots.

![alt text](screenshots/image-2.png)

## 6. Lot Splitting
- Check whether the parent lot exists.
- Allow splitting only when the lot is available.
- Require at least two child lots.
- Validate that child quantities are positive.
- Ensure the sum of child quantities equals the parent quantity.
- Create child lot records.
- Record split genealogy links.
- Update the parent lot status to consumed.

## 7. Validation and Error Handling
- HTTP 201 – Resource created successfully.
- HTTP 400 – Invalid JSON request.
- HTTP 409 – Conflict, such as an unavailable lot.
- HTTP 422 – Validation error.

![alt text](screenshots/test.png)

## 8. Testing
Test the API endpoints using Postman:
- Create a lot with valid data.
- Try creating a duplicate lot.
- Retrieve all lots.
- Split an available lot.
- Try splitting a held or consumed lot.
- Test invalid quantities and mismatched split totals.

![alt text](screenshots/image-1.png)

