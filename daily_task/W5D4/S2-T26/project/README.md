# S2-T26 – Flask + SQLAlchemy ORM CRUD Lab

A beginner-friendly Flask REST API using SQLAlchemy ORM and MySQL (through PyMySQL).

## Features

- Author CRUD
- Book CRUD
- Member CRUD
- One-to-many relationship: one Author can have many Books
- MySQL database connection
- JSON API responses

## 1. Requirements

- Python 3.10 or newer
- MySQL Server 8.x
- Postman (for API testing)

## 2. Create the database

Open MySQL Workbench or the MySQL command line and run:

```sql
CREATE DATABASE s2_t26_library;
```

## 3. Create and activate a virtual environment

Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

## 4. Install packages

```powershell
python -m pip install -r requirements.txt
```

## 5. Configure the database connection

Open `config.py` and replace `YOUR_PASSWORD` with your MySQL root password.

Alternatively, set the environment variable in PowerShell:

```powershell
$env:DATABASE_URL = "mysql+pymysql://root:YOUR_PASSWORD@localhost:3306/s2_t26_library"
```

If your MySQL user is not `root`, replace the username too. URL-encode special characters in the password if needed.

## 6. Run the Flask application

```powershell
python app.py
```

The app runs at `http://127.0.0.1:5000`.

The tables are created automatically when the application starts.

## 7. Postman testing

Use `http://127.0.0.1:5000` as the base URL. For POST and PUT requests, choose **Body → raw → JSON**.

### Authors

**Create author** – `POST /api/authors`

```json
{
  "name": "Jane Austen",
  "email": "jane@example.com"
}
```

**List authors** – `GET /api/authors`

**Get one author** – `GET /api/authors/1`

**Update author** – `PUT /api/authors/1`

```json
{
  "name": "Jane Austen Updated"
}
```

**Delete author** – `DELETE /api/authors/1`

### Books

Create an author first, then use the returned `author_id`.

**Create book** – `POST /api/books`

```json
{
  "title": "Pride and Prejudice",
  "isbn": "ISBN-1001",
  "author_id": 1
}
```

**List books** – `GET /api/books`

**Get one book** – `GET /api/books/1`

**Update book** – `PUT /api/books/1`

```json
{
  "title": "Pride and Prejudice - Updated"
}
```

**Delete book** – `DELETE /api/books/1`

### Members

**Create member** – `POST /api/members`

```json
{
  "name": "Alex Kumar",
  "email": "alex@example.com"
}
```

**List members** – `GET /api/members`

**Get one member** – `GET /api/members/1`

**Update member** – `PUT /api/members/1`

```json
{
  "name": "Alex K"
}
```

**Delete member** – `DELETE /api/members/1`

## 8. Expected relationship

- `authors.author_id` is the primary key.
- `books.author_id` is a foreign key referencing `authors.author_id`.
- One author can have multiple books.
- Each book belongs to one author.
- Members are independent in this exercise.

## 9. Important learning points

- A model is a Python class mapped to a database table.
- `mapped_column()` defines a database column.
- `ForeignKey()` connects related tables.
- `relationship()` provides the ORM relationship between Python objects.
- `SessionLocal()` creates a database session.
- `session.add()` stages a new object.
- `session.commit()` saves changes.
- `session.get()` retrieves a row by primary key.
- `session.delete()` deletes an object.

## Troubleshooting

- **Access denied:** Check MySQL username and password.
- **Unknown database:** Create `s2_t26_library` in MySQL.
- **Can't connect to MySQL:** Make sure the MySQL service is running.
- **Package not found:** Activate `.venv` and run `python -m pip install -r requirements.txt`.

This is a training exercise. It uses `create_all()` for convenience; production applications should use database migrations and stronger configuration/secrets management.
