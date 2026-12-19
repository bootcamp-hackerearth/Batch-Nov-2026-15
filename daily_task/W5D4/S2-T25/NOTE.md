# SQLAlchemy ORM Models & CRUD in Flask

## Sprint 2 -- W5D4 \| Task S2-T25

## 1. What is SQLAlchemy?

SQLAlchemy is a Python library that helps an application work with a
database. It lets us use Python code to create, read, update, and delete
database records.

## 2. What is ORM?

ORM means **Object Relational Mapper**.

It connects Python classes and objects to relational database tables and
rows: - A Python **class** represents a database table. - A class
**attribute** represents a table column. - An object represents a row in
that table.

## 3. What is a Model?

A model is a Python class that defines the structure of a database
table.

Example from MFG-CP-03:

``` python
class Lot(Base):
    __tablename__ = "lot"

    lot_id = mapped_column(String(36), primary_key=True)
    item_id = mapped_column(String(100), nullable=False)
```

In this example: - `Lot` is the model class. - `lot` is the database
table name. - `lot_id` and `item_id` are columns. - `primary_key=True`
makes `lot_id` the unique identifier for each row.

## 4. Important terms

-   **Column:** A field in a database table.
-   **Primary key (PK):** Uniquely identifies each row.
-   **Foreign key (FK):** Creates a relationship with another table.
-   **Session:** A workspace used to perform database operations and
    manage transactions.
-   **Commit:** Saves pending changes to the database.
-   **Rollback:** Cancels uncommitted changes.

## 5. What is CRUD?

CRUD means the four basic database operations:

  Operation   Meaning             MFG-CP-03 example
  ----------- ------------------- --------------------------------
  Create      Add a new record    Create a raw material lot
  Read        Retrieve a record   Find a lot by its ID
  Update      Change a record     Update a lot's quantity
  Delete      Remove a record     Delete a record when permitted

## 6. How it is used in Flask

A Flask API endpoint receives an HTTP request. It uses a SQLAlchemy
session to interact with the database, then returns a response.

Example flow:

1.  The client sends a request to a Flask endpoint.
2.  Flask reads and validates the request data.
3.  SQLAlchemy uses a session to query or change database records.
4.  The application commits changes when needed.
5.  Flask returns a JSON response.

## 7. Where it is used in MFG-CP-03

MFG-CP-03 uses SQLAlchemy models for tables such as: - `lot` -
`production_order` - `genealogy_link` - `serial` - `shipment` -
`shipment_line`

For example, when a new raw material lot is created, the Flask endpoint
validates the input, creates a `Lot` model object, adds it to the
session, and commits it to the database.

## 8. Quick revision

-   SQLAlchemy helps Python applications work with databases.
-   ORM maps Python classes to database tables.
-   Models define table structures.
-   Sessions manage database operations.
-   CRUD stands for Create, Read, Update, and Delete.
-   Flask endpoints use SQLAlchemy to perform database operations.

**In simple words:** SQLAlchemy lets us work with database records using
Python classes and objects instead of writing every database operation
as raw SQL.
