
# RESTful API Design - Library Management System

## 1. Books API

| Method | URL | Purpose | Status Code |
|---|---|---|---|
| GET | /api/v1/books | Get all books | 200 OK |
| GET | /api/v1/books/4 | Get one book | 200 OK |
| POST | /api/v1/books | Create a new book | 201 Created |
| PUT | /api/v1/books/4 | Update complete book | 200 OK |
| DELETE | /api/v1/books/4 | Delete a book | 204 No Content |

## 2. Members API

| Method | URL | Purpose | Status Code |
|---|---|---|---|
| GET | /api/v1/members | Get all members | 200 OK |
| GET | /api/v1/members/10 | Get one member | 200 OK |
| POST | /api/v1/members | Create a member | 201 Created |
| PUT | /api/v1/members/10 | Update complete member | 200 OK |
| DELETE | /api/v1/members/10 | Delete a member | 204 No Content |

## 3. Nested Resource - Member Loans

| Method | URL | Purpose | Status Code |
|---|---|---|---|
| GET | /api/v1/members/10/loans | Get member's active loans | 200 OK |
| GET | /api/v1/members/10/loans/25 | Get a particular loan | 200 OK |
| POST | /api/v1/members/10/loans | Create a new loan | 201 Created |

## 4. PUT vs PATCH

PUT is selected because it replaces the complete
resource. It is idempotent.

PATCH updates only selected fields.

## 5. Correcting Bad URLs

| Bad URL | Correct URL | Rule Violated |
|---|---|---|
| GET /getBooks | GET /api/v1/books | Used a verb instead of a noun |
| POST /addNewBook | POST /api/v1/books | Used an action in the URL |
| POST /removeBook?id=4 | DELETE /api/v1/books/4 | Used POST instead of DELETE and put ID in query |
| GET /book/4/getLoans | GET /api/v1/books/4/loans | Used verbs and singular resource naming |

