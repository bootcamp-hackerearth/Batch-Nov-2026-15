# SQLAlchemy ORM Models & CRUD – Personal Notes

## 1. What is SQLAlchemy?

- SQLAlchemy is a Python SQL toolkit and Object Relational Mapper (ORM).
- It allows Python applications to interact with databases.
- We can perform database operations using Python classes and objects instead of writing SQL queries manually.

**My understanding:** SQLAlchemy acts as a bridge between Python code and a relational database.

## 2. What is ORM?

ORM stands for Object Relational Mapping.

It maps:
- Python classes → Database tables
- Class attributes → Table columns
- Class objects → Table rows
- Object operations → SQL operations

**Example:**

A Python class called `Student` can represent a database table called `students`.

## 3. What is a Model?

- A model is a Python class representing a database table.
- Each model contains attributes representing table columns.
- Models define the structure of our database.

**Example:**

```python
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class Student(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True)
```

**Important terms:**

| Term | Meaning |
|---|---|
| db.Model | Base class for models |
| db.Column | Defines a table column |
| Integer | Integer data type |
| String(100) | String with maximum length |
| primary_key | Uniquely identifies each row |
| nullable=False | Value cannot be NULL |
| unique=True | Prevents duplicate values |

## 4. Database Configuration in Flask

We configure the database connection using Flask application settings.

```python
app.config["SQLALCHEMY_DATABASE_URI"] = (
    "mysql+pymysql://username:password@localhost/database_name"
)

app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)
```

**Important:**

- `SQLALCHEMY_DATABASE_URI` specifies the database connection.
- `pymysql` is a Python driver used to connect to MySQL.
- `db.init_app(app)` connects SQLAlchemy with the Flask application.

Never expose database passwords in public GitHub repositories.

## 5. Creating Database Tables

After defining the models, we create tables using:

```python
with app.app_context():
    db.create_all()
```

**Remember:**
- `create_all