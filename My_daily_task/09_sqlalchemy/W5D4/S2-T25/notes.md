# SQLAlchemy ORM Models & CRUD in Flask

## What is SQLAlchemy?
- SQLAlchemy is a Python ORM (Object Relational Mapper).
- It helps us interact with databases using Python classes instead of raw SQL.
- A class represents a table.
- An object represents a row in that table.

### Why Use SQLAlchemy?
- Reduces SQL code.
- Easier database management.
- Database-independent.
- Integrates well with Flask.

---

# Flask-SQLAlchemy Setup

## Installation

```bash
pip install flask-sqlalchemy
```

## Configuration

```python
from flask import Flask
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///traceability.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)
```

---

# ORM Models

## Creating a Model

```python
class Lot(db.Model):
    __tablename__ = "lots"

    id = db.Column(db.Integer, primary_key=True)
    lot_number = db.Column(db.String(50), nullable=False)
    status = db.Column(db.String(20), default="available")

    def __repr__(self):
        return f"<Lot {self.lot_number}>"
```

### Common Column Types

```python
db.Integer
db.String(length)
db.Float
db.Boolean
db.DateTime
db.Text
```

### Constraints

```python
primary_key=True
nullable=False
unique=True
default="value"
```

---

# Creating Tables

```python
with app.app_context():
    db.create_all()
```

This creates all tables defined in models.

---

# CRUD Operations

CRUD stands for:

- Create
- Read
- Update
- Delete

---

# 1. CREATE

Add a new lot to the database.

```python
new_lot = Lot(
    lot_number="LOT-101",
    status="available"
)

db.session.add(new_lot)
db.session.commit()
```

### Project Example

```python
hold_lot = Lot(
    lot_number="LOT-102",
    status="hold"
)

db.session.add(hold_lot)
db.session.commit()
```

---

# 2. READ

## Get All Records

```python
lots = Lot.query.all()
```

## Get By ID

```python
lot = Lot.query.get(1)
```

## Filter Records

```python
lot = Lot.query.filter_by(
    lot_number="LOT-101"
).first()
```

## Get Lots on Hold

```python
hold_lots = Lot.query.filter_by(
    status="hold"
).all()
```

---

# 3. UPDATE

Update an existing record.

```python
lot = Lot.query.get(1)

lot.status = "hold"

db.session.commit()
```

### Release a Lot

```python
lot.status = "available"

db.session.commit()
```

---

# 4. DELETE

Delete a record.

```python
lot = Lot.query.get(1)

db.session.delete(lot)
db.session.commit()
```

---

# Using CRUD in Flask Routes

## Create

```python
@app.route("/lots", methods=["POST"])
def create_lot():
    lot = Lot(
        lot_number="LOT-201",
        status="available"
    )

    db.session.add(lot)
    db.session.commit()

    return {"message": "Lot created"}, 201
```

---

## Read

```python
@app.route("/lots", methods=["GET"])
def get_lots():
    lots = Lot.query.all()

    return [
        {
            "id": lot.id,
            "lot_number": lot.lot_number,
            "status": lot.status
        }
        for lot in lots
    ]
```

---

## Update

```python
@app.route("/lots/<int:id>/hold", methods=["POST"])
def place_hold(id):
    lot = Lot.query.get_or_404(id)

    lot.status = "hold"

    db.session.commit()

    return {"message": "Lot placed on hold"}
```

---

## Delete

```python
@app.route("/lots/<int:id>", methods=["DELETE"])
def delete_lot(id):
    lot = Lot.query.get_or_404(id)

    db.session.delete(lot)
    db.session.commit()

    return {"message": "Lot deleted"}
```

---

# SQLAlchemy Session

The session manages database transactions.

```python
db.session.add(object)
db.session.commit()
db.session.rollback()
db.session.delete(object)
```

### Commit
Saves changes permanently.

### Rollback
Undo changes if an error occurs.

---

# Key Methods

| Method | Purpose |
|----------|----------|
| add() | Insert record |
| commit() | Save changes |
| rollback() | Undo changes |
| delete() | Remove record |
| query.all() | Get all rows |
| query.get() | Get row by ID |
| filter_by() | Filter records |
| first() | Get first match |
| get_or_404() | Return object or 404 |

---
