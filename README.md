# MFG-CP-03 – Production Traceability & Lot Genealogy

## 1. Project Overview

MFG-CP-03 is a production traceability system designed to track raw material lots, production orders, finished goods, serial numbers, and shipments.

The system maintains relationships between materials and finished products so that users can trace where a product came from and where a particular lot has been used.

### Main Objectives

- End-to-end production traceability.
- Backward tracing from a finished product to its source lots.
- Forward tracing from a raw material lot to affected products and customers.
- Lot genealogy through split and merge operations.
- Faster recall investigations.

## 2. Technology Stack

| Area | Technology |
|---|---|
| Programming language | Python |
| Backend framework | Flask |
| Database | MySQL |
| ORM | SQLAlchemy |
| Database migrations | Flask-Migrate / Alembic |
| Testing | pytest |
| Database driver | PyMySQL |
| Environment variables | python-dotenv |

## 3. Project Features

| Feature | Description |
|---|---|
| Lot Management | Create and manage production lots. |
| Lot Splitting | Split a parent lot into multiple child lots. |
| Lot Merging | Combine compatible lots into a new lot. |
| Production Orders | Create production orders and record material consumption. |
| Serial Management | Generate and register finished-product serial numbers. |
| Shipment Management | Record shipments of serialised products or lot quantities. |
| Backward Traceability | Trace a serial number or lot back to its source materials and production orders. |
| Forward Traceability | Find production orders, serials, shipments, and customers affected by a lot. |
| Recall Scope | Identify affected serials, shipments, customers, and remaining stock. |
| Lot Hold and Release | Place lots on hold and release them with quality approval. |

## 4. Database Tables

The application uses the following six main tables:

| Table | Purpose |
|---|---|
| `lot` | Stores lot information, quantities, item details, and status. |
| `production_order` | Stores production order information. |
| `serial` | Stores finished-product serial numbers and their production orders. |
| `genealogy_link` | Maintains relationships between lots, production orders, and serials. |
| `shipment` | Stores shipment and customer information. |
| `shipment_line` | Stores the individual lots or serial numbers included in shipments. |

The `genealogy_link` table is especially important because it maintains the relationships required for backward and forward traceability.

## 5. Project Structure

```text
mfg-cp-03/
│
├── docs/
│   ├── api_list_sprint2.md
│   └── decisions_and_assumptions.md
│
├── migrations/
│   ├── versions/
│   └── ...
│
├── traceability/
│   ├── api/
│   │   ├── lots/
│   │   ├── production_orders/
│   │   ├── serials/
│   │   ├── shipments/
│   │   ├── trace/
│   │   └── recall/
│   │
│   ├── database/
│   │   ├── models/
│   │   ├── connection.py
│   │   └── init_db.py
│   │
│   ├── tests/
│   ├── trace/
│   ├── config.py
│   └── ...
│
├── .env.example
├── .gitignore
├── requirements.txt
├── run.py
└── README.md
```

## 6. Setup Instructions

### Prerequisites

- Python 3.10 or later
- MySQL Server
- Git

### Step 1: Clone the repository

```bash
git clone <repository-url>
cd mfg-cp-03
```

### Step 2: Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### Step 3: Install dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure environment variables

Copy `.env.example` to `.env`.

Configure the values in `.env`:

```env
DATABASE_URL=mysql+pymysql://root:YOUR_PASSWORD@localhost:3306/traceability
SERIAL_PREFIX_LENGTH=4
RECALL_MAX_DEPTH=20
TRACE_TIMEOUT_SECONDS=300
SECRET_KEY=change-this-to-a-secret-value
FLASK_DEBUG=True
```

Replace `YOUR_PASSWORD` with your local MySQL password.

Do not commit `.env` or expose database passwords and secret keys.

### Step 5: Create the MySQL database

Open MySQL and execute:

```sql
CREATE DATABASE traceability;
```

### Step 6: Run database migrations

Apply the existing migrations:

```powershell
python -m flask --app traceability.api:create_app db upgrade
```

Check the current migration:

```powershell
python -m flask --app traceability.api:create_app db current
```

To inspect migration history:

```powershell
python -m flask --app traceability.api:create_app db history
```

### Step 7: Start the Flask application

```powershell
python run.py
```

The API will be available at:

```text
http://127.0.0.1:5000
```

## 7. API Endpoints

The application exposes the following main API endpoints.

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/v1/lots` | Create a lot. |
| POST | `/api/v1/lots/{lot_id}/split` | Split a lot. |
| POST | `/api/v1/production-orders/{po_id}/consume` | Consume a lot for a production order. |
| POST | `/api/v1/serials` | Register a finished-product serial number. |
| POST | `/api/v1/shipments` | Create a shipment. |
| GET | `/api/v1/trace/backward?serial={serial_no}` | Trace backward from a serial number. |
| GET | `/api/v1/trace/backward?lot={lot_id}` | Trace backward from a lot. |
| GET | `/api/v1/trace/forward?lot={lot_id}` | Trace forward from a lot. |
| GET | `/api/v1/recall-scope?lot_number={lot_number}` | Calculate the recall scope of a lot number. |
| POST | `/api/v1/lots/{lot_id}/hold` | Place a lot on hold. |
| POST | `/api/v1/lots/{lot_id}/release` | Release a lot with quality approval. |

Additional endpoints include production-order creation and lot merging.

### Important HTTP Status Codes

| Status | Meaning |
|---|---|
| 200 | Request completed successfully. |
| 201 | Resource created successfully. |
| 404 | Requested resource not found. |
| 409 | Conflict or invalid resource state. |
| 422 | Validation error. |
| 500 | Internal database or server error. |

## 8. Traceability Operations

### Backward Traceability

Backward traceability identifies the source materials used to manufacture a product.

It can start with either a serial number or a lot ID.

The API follows genealogy relationships to identify the relevant production orders and source lots.

Endpoint:

```text
GET /api/v1/trace/backward?serial={serial_no}
```

or

```text
GET /api/v1/trace/backward?lot={lot_id}
```

### Forward Traceability

Forward traceability identifies where a particular lot has been used.

It follows split and merge relationships, identifies production orders that consumed the reached lots, finds the associated serial numbers, and checks shipment records to identify affected customers.

Endpoint:

```text
GET /api/v1/trace/forward?lot={lot_id}
```

### Recall Scope

The recall API identifies the affected serial numbers, shipments, and customers associated with a lot number.

It also calculates the remaining stock of the recalled item or items.

The `in_stock_qty` calculation includes remaining quantities from lots with these statuses:

- `available`
- `released`
- `hold`

Consumed lots are excluded. Quantities belonging to different items, such as finished goods, are not added to the recalled item's stock quantity.

Endpoint:

```text
GET /api/v1/recall-scope?lot_number={lot_number}
```

## 9. Running Tests

Run the complete test suite:

```powershell
python -m pytest
```

Run recall-related tests:

```powershell
python -m pytest .\traceability\tests -q -k recall
```

Run a specific test file:

```powershell
python -m pytest .\traceability\tests\test_api_endpoints.py -v
```

The tests cover API functionality, validation, database operations, and traceability behaviour.

## 10. Database Migration Workflow

Flask-Migrate is used to manage database schema changes.

After modifying database models, generate a migration:

```powershell
python -m flask --app traceability.api:create_app db migrate -m "describe schema change"
```

Apply the migration:

```powershell
python -m flask --app traceability.api:create_app db upgrade
```

Check for model changes that have not been included in migrations:

```powershell
python -m flask --app traceability.api:create_app db check
```

## 11. Important Design Decisions

- Python is used according to the sprint backlog instead of the Java/Spring Boot stack mentioned in the original TDD.
- Flask, MySQL, and SQLAlchemy are used for Sprint 2.
- Lot genealogy is maintained through `genealogy_link`.
- Parent lots that are fully split or merged are marked as consumed, while their genealogy history is retained.
- A lot number can identify multiple lots belonging to different items or suppliers.
- Shipment lines are validated before shipment changes are committed.
- A serial number can only be shipped once.
- Recall stock includes available, released, and held quantities of the recalled item or items.
- Original genealogy records are retained when corrections are recorded.

Refer to `docs/decisions_and_assumptions.md` for the detailed project decisions and assumptions.

## 12. Current Scope and Future Work

The current implementation covers the core traceability functionality and Sprint 2 backend APIs.

Potential future work includes:

- Frontend development.
- User authentication and authorization.
- Production dashboards.
- Improved recall reporting.
- Additional quality-management workflows.

---

**Project:** MFG-CP-03 – Production Traceability & Lot Genealogy  
**Backend:** Python, Flask, SQLAlchemy  
**Database:** MySQL  
**Testing:** pytest