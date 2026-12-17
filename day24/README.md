# Day 24 - Trainee API

A simple Flask REST API for the Day 24 wiring, error handling, CORS and testing tasks.

## 1. Setup

Create two separate MySQL databases:

```sql
CREATE DATABASE trainee_api_dev;
CREATE DATABASE trainee_api_test;
```

Copy `.env.example` to `.env` and update the MySQL password. Do not use the development database for tests.

## 2. Install and run

```powershell
python -m venv venv
.\venv\Scripts\Activate
pip install -r requirements.txt
python run.py
```

On first run, create the tables using:

```powershell
flask --app run init-db
```

API base URL: `http://127.0.0.1:5000/api/v1`

## 3. Endpoints

- `GET /trainees` - list, optional `?status=passing&page=1&per_page=10`
- `GET /trainees/<id>` - get one
- `POST /trainees` - create
- `PUT /trainees/<id>` - replace/update
- `PATCH /trainees/<id>` - partial update
- `DELETE /trainees/<id>` - delete (204)
- `GET /batches`
- `GET /batches/<id>`
- `GET /batches/<id>/trainees`

Example POST JSON:

```json
{
  "name": "Alice",
  "email": "alice@example.com",
  "score": 92,
  "batch_id": 1
}
```

Create a batch first through MySQL or add one with the Flask shell. Example SQL:

```sql
INSERT INTO batches (name) VALUES ('POD 15');
```

## 4. Tests

Make sure `.env` has a separate `TEST_DATABASE_URL` pointing to `trainee_api_test`.

```powershell
pytest -v
pytest --cov=api --cov-report=term-missing
```

Tests create and drop tables in the test database. They never use `DATABASE_URL`.
