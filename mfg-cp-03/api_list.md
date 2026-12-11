# Sprint 2 – API List (MFG-CP-03)

## 1. Student Management APIs

| # | HTTP Method | API Endpoint | Purpose |
|---|---|---|---|
| 1 | POST | `/api/students/` | Create a student |
| 2 | GET | `/api/students/` | Get all students |
| 3 | GET | `/api/students/{id}` | Get a student by ID |
| 4 | PUT | `/api/students/{id}` | Update a student |
| 5 | DELETE | `/api/students/{id}` | Delete a student |

## 2. Manufacturing Traceability APIs

| # | HTTP Method | API Endpoint | Purpose |
|---|---|---|---|
| 6 | POST | `/api/v1/lots/` | Create a material lot |
| 7 | POST | `/api/v1/lots/{lot_id}/split` | Split a lot into child lots |
| 8 | POST | `/api/v1/production-orders/{po_id}/consume` | Record raw-material consumption |
| 9 | POST | `/api/v1/serials/` | Register a finished-product serial number |
| 10 | POST | `/api/v1/shipments/` | Create a shipment |
