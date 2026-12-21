# Production Traceability & Lot Genealogy – API Documentation

## Base URL
```text
http://127.0.0.1:5000
```

## API Endpoints

### 1. Lot Management

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/lots` | Create a new lot |
| GET | `/api/lots` | Get all lots |
| GET | `/api/lots/<lot_id>` | Get lot details |
| GET | `/api/lots/search?q=` | Search lots |
| POST | `/api/lots/<lot_id>/split` | Split a lot |
| POST | `/api/lots/merge` | Merge multiple lots |

### 2. Production Management

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/production/orders` | Create a production order |
| GET | `/api/production/orders` | Get all production orders |
| GET | `/api/production/orders/<po_id>` | Get production order details |
| GET | `/api/production/orders/<po_id>/consumptions` | Get lot consumption details |
| POST | `/api/production/orders/<po_id>/consumptions` | Record lot consumption |

### 3. Serial Number Management

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/serials/generate` | Generate serial numbers |
| POST | `/api/serials/register` | Register a serial number |
| GET | `/api/serials` | Get all serial numbers |
| GET | `/api/serials/search?q=` | Search serial numbers |
| GET | `/api/serials/<serial_no>` | Get serial number details |

### 4. Shipment Management

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/shipments/serial` | Create shipment using serial numbers |
| POST | `/api/shipments/bulk-lot` | Create bulk lot shipment |
| GET | `/api/shipments` | Get all shipments |
| GET | `/api/shipments/<ship_id>` | Get shipment details |

### 5. Traceability Management

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/trace/backward/<lot_id>` | Trace the parent and source lots |
| GET | `/api/trace/forward/<lot_id>` | Trace downstream and child lots |
| GET | `/api/trace/recall/<lot_id>` | Identify affected lots and serial numbers |

### 6. Hold Management

Add the hold management endpoints here after confirming the exact routes in the project.

## HTTP Methods

| Method | Purpose |
|---|---|
| GET | Retrieve data |
| POST | Create or submit data |
| PUT | Update existing data |
| DELETE | Delete data |

## Running the Application

```bash
python app.py
```

## Running Tests

```bash
python -m pytest -v
```
