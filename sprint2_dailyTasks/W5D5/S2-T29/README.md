
# Student Management API

A beginner-friendly REST API built using Flask, Flask-SQLAlchemy, Flask-Migrate and SQLite.

## Features

- Create a student
- Retrieve all students
- Retrieve a student by ID
- Delete a student
- Database schema migrations using Flask-Migrate
- Environment-based configuration using `.env`

## Technologies

- Python
- Flask
- Flask-SQLAlchemy
- Flask-Migrate
- SQLite
- Postman

## Project Setup

### 1. Clone the repository

```bash
git clone <repository-url>
cd S2-T29
```

### 2. Create and activate virtual environment

Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```powershell
python -m pip install Flask Flask-SQLAlchemy Flask-Migrate python-dotenv
```

### 4. Configure environment variables

Create a `.env` file using `.env.example` as a template.

Example:

```env
SECRET_KEY=your-secret-key
DATABASE_URL=sqlite:///students.db
```

### 5. Apply database migrations

```powershell
py -m flask --app run db upgrade
```

### 6. Start the application

```powershell
py -m flask --app run run --debug
```

Server URL: http://127.0.0.1:5000

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Check API status |
| GET | `/api/students` | Retrieve all students |
| GET | `/api/students/<id>` | Retrieve one student |
| POST | `/api/students` | Create a student |
| DELETE | `/api/students/<id>` | Delete a student |

## Sample POST Request

Endpoint:

`POST /api/students`

Request body:

```json
{
    "name": "Rahul",
    "email": "rahul@example.com",
    "age": 21
}
```

Successful response: `201 Created`

## Error Responses

- `400 Bad Request` – Invalid request data.
- `404 Not Found` – Student does not exist.
- `409 Conflict` – Duplicate email or creation conflict.

## Database Migrations

Initialize migrations:

```powershell
py -m flask --app run db init
```

Generate migration:

```powershell
py -m flask --app run db migrate -m "Migration message"
```

Apply migration:

```powershell
py -m flask --app run db upgrade
```

View migration history:

```powershell
py -m flask --app run db history
```

## Postman Testing

Import the collection from:

`postman/S2-T29_Student_API.postman_collection.json`

Test the GET, POST and DELETE endpoints.

## Security

- Store secrets in `.env`.
- Never commit `.env`.
- Use `.env.example` to document required configuration variables.
