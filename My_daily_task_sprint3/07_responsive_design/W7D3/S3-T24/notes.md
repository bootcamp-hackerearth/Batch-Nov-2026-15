# Shipment Management

## Overview
Implemented the Shipment Management frontend for the TraceFlow project using HTML, CSS, Bootstrap 5 and JavaScript.

Supports:
- Serial Shipment
- Bulk Lot Shipment
- Shipment History
- View Shipment Details

![alt text](screenshots/image.png)

## API Endpoints

![alt text](screenshots/image-1.png)

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/shipments/serial` | Create serial shipment |
| POST | `/api/shipments/bulk-lot` | Create bulk shipment |
| GET | `/api/shipments` | Get all shipments |
| GET | `/api/shipments/<ship_id>` | Get shipment details |

![alt text](screenshots/image-2.png)

## Validation
- Customer ID is required.
- Serial numbers cannot be empty or duplicated.
- Invalid serial numbers are rejected.
- Shipment quantity must be positive.
- Held or consumed lots cannot be shipped.
- Shipment quantity cannot exceed available lot quantity.
