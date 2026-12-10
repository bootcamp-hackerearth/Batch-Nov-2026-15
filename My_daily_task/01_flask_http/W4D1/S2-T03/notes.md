# MySQL Tables Using Flask and SQLAlchemy

Created two MySQL tables, `lot` and `production_order`, using SQLAlchemy ORM models in Flask.

## 2. Project Structure

```text
project_backend/
│
├── venv/
├── app.py
├── config.py
├── models.py
├── requirements.txt

```

## 3. Environment Setup

Created and activated a Python virtual environment.

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

## 4. Install Dependencies

Installed the required packages:

```powershell
pip install -r requirements.txt
```

Packages used:
- Flask – Python web framework.
- Flask-SQLAlchemy – Integrates SQLAlchemy with Flask.
- SQLAlchemy – ORM for database operations.
- PyMySQL – Connects Python with MySQL.

## 5. MySQL Database Creation

Created the database using MySQL CommandLine.

```sql
CREATE DATABASE production_traceability;

USE production_traceability;
```

## 6. Configuration

Configured the MySQL database connection in `config.py`.

- Database: `production_traceability`
- Driver: PyMySQL
- Host: localhost
- Port: 3306

## 7. SQLAlchemy Models

Created two SQLAlchemy models in `models.py`.

### A. Lot Table

Stores information about raw materials and finished goods.

![alt text](screenshots/lot.png)

| Field | Data Type | Constraint |
|---|---|---|
| lot_id | VARCHAR(36) | Primary Key |
| item_id | VARCHAR(100) | NOT NULL |
| lot_number | VARCHAR(100) | NOT NULL |
| quantity | NUMERIC(12,3) | NOT NULL |
| unit | VARCHAR(30) | NOT NULL |
| status | VARCHAR(20) | NOT NULL |
| supplier_id | VARCHAR(100) | Nullable |
| supplier_lot_no | VARCHAR(100) | Nullable |
| received_at | DATETIME | NOT NULL |

Constraints:
- Lot ID is the primary key.
- Quantity cannot be negative.
- Status must be available, hold, released, or consumed.
- Item ID, supplier ID, and lot number have a unique combination.

### B. Production Order Table

Stores information about production orders.

![alt text](screenshots/product.png)

| Field | Data Type | Constraint |
|---|---|---|
| po_id | VARCHAR(100) | Primary Key |
| item_id | VARCHAR(100) | NOT NULL |
| qty_planned | NUMERIC(12,3) | NOT NULL |
| qty_good | NUMERIC(12,3) | NOT NULL |
| started_at | DATETIME | Nullable |
| finished_at | DATETIME | Nullable |

Constraints:
- PO ID is the primary key.
- Planned quantity cannot be negative.
- Good quantity cannot be negative.
- Good quantity cannot exceed planned quantity.

## 8. Run the Application

```powershell
python app.py
```

Expected output:

```text
Lot and Production Order tables created successfully!
```

## 9. Verify Database Tables

Executed the following SQL commands in MySQL Workbench.

```sql
USE production_traceability;

SHOW TABLES;

DESCRIBE lot;

DESCRIBE production_order;
```

Verified that both tables were created successfully.
