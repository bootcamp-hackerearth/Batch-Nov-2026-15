# S2-T10 – SQL DDL: Databases, Tables & Constraints

## 1. What is SQL DDL?

DDL stands for **Data Definition Language**.

SQL DDL is used to create, modify, and delete the structure of a database and its tables.

It defines how data is organised and stored in a database.

## 2. Why do we use DDL?

- To create databases and tables.
- To define table columns and data types.
- To set primary keys and foreign keys.
- To apply constraints to maintain data accuracy.
- To modify or delete database structures.

## 3. Important DDL Commands

| Command | Purpose |
|---|---|
| CREATE | Creates a database or table. |
| ALTER | Modifies an existing table. |
| DROP | Deletes a database or table. |
| TRUNCATE | Deletes all records from a table but keeps its structure. |

## 4. Important Database Terms

### Database
A database is a collection of organised data.

### Table
A table stores data in rows and columns.

### Column
A column represents a particular field, such as customer_id or quantity.

### Data Type
A data type defines what kind of value a column can store.

Examples:
- INT – Whole numbers.
- VARCHAR – Variable-length text.
- DATE – Date values.
- DECIMAL – Decimal numbers.

### Primary Key (PK)
A primary key uniquely identifies each record in a table.

Example: `ship_id`

### Foreign Key (FK)
A foreign key connects one table to another table using a referenced key.

Example: `shipment_line.ship_id` references `shipment.ship_id`.

## 5. Important SQL Constraints

Constraints are rules applied to table columns to maintain valid data.

| Constraint | Purpose |
|---|---|
| PRIMARY KEY | Uniquely identifies each record. |
| FOREIGN KEY | Establishes a relationship between tables. |
| NOT NULL | Does not allow empty values. |
| UNIQUE | Prevents duplicate values. |
| CHECK | Ensures values satisfy a condition. |
| DEFAULT | Provides a default value when no value is supplied. |

## 6. Practical Example from MFG-CP-03

In the MFG-CP-03 project, we use shipment and shipment_line tables to store shipment information.

### Shipment Table

```sql
CREATE TABLE shipment (
    ship_id VARCHAR(100) PRIMARY KEY,
    customer_id TEXT NOT NULL,
    ship_date DATE NOT NULL
);
```

This table stores shipment details such as shipment ID, customer ID, and shipment date.

### Shipment Line Table

```sql
CREATE TABLE shipment_line (
    shipment_line_id VARCHAR(36) PRIMARY KEY,
    ship_id VARCHAR(100) NOT NULL,
    serial_no VARCHAR(255),
    lot_id VARCHAR(36),
    qty DECIMAL(12,3) NOT NULL,

    FOREIGN KEY (ship_id) REFERENCES shipment(ship_id),
    FOREIGN KEY (serial_no) REFERENCES serial(serial_no),
    FOREIGN KEY (lot_id) REFERENCES lot(lot_id)
);
```

This table stores the items or quantities included in a shipment.

The foreign keys connect shipment lines with shipment, serial, and lot records.

## 7. Where is DDL Used in MFG-CP-03?

DDL is used to create and maintain the database structure of our manufacturing traceability application.

Examples:

- Creating the lot table to store raw material information.
- Creating the production_order table to store production details.
- Creating the serial table to store finished product serial numbers.
- Creating the genealogy_link table to maintain material-to-product relationships.
- Creating shipment and shipment_line tables to maintain shipment information.

## 8. SQL DDL and SQLAlchemy

In our project, we use SQLAlchemy to define database tables through Python classes.

Example:

```python
class Shipment(Base):
    __tablename__ = "shipment"

    ship_id = mapped_column(
        String(100),
        primary_key=True
    )
```

Here:
- `Shipment` is the Python model class.
- `__tablename__` defines the database table name.
- `ship_id` is a table column.
- `primary_key=True` makes it the primary key.

We use `Base.metadata.create_all()` to create registered tables in the database if they do not already exist.
