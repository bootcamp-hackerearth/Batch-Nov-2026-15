# Flask REST API – Production Traceability

## APIs Implemented

### 1. Material Consumption API

**Endpoint:** `POST /api/v1/production-orders/{po_id}/consume`

- Records raw material consumption for a production order.
- Validates production order and lot details.
- Checks lot availability and quantity.
- Updates the available lot quantity.
- Creates a genealogy consumption link.
- Returns `201 Created` with `link_id`.
- Handles held lots (`409`) and insufficient quantity (`422`).

![alt text](screenshots/image.png)

### 2. Serial Registration API

**Endpoint:** `POST /api/v1/serials`

- Registers finished product serial numbers.
- Validates serial number format and check digit.
- Checks production order and item ID.
- Prevents duplicate serial registration.

![alt text](screenshots/image-1.png)

- Returns `201 Created` with `serial_no`.

![alt text](screenshots/image-2.png)

- Returns `422` for invalid serial check digits (R-08).

### 3. Shipment Creation API

**Endpoint:** `POST /api/v1/shipments`

- Creates customer shipments.
- Supports serial-based and lot-based shipment lines.
- Validates serial and lot availability.
- Checks whether a lot is on hold.
- Updates serial status and lot quantity.
- Saves shipment and shipment line records.
- Returns `201 Created` with `ship_id`.
- Returns `409` when a shipment refers to a held lot.

![alt text](screenshots/image-3.png)
