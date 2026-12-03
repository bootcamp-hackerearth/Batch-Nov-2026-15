# Shipment Models

## 1. Shipment Model

- Created the `Shipment` model.
- Mapped it to the `shipment` database table.
- Added the following fields:
  - `ship_id` – Primary key.
  - `customer_id` – Customer reference.
  - `ship_date` – Shipment date.

![alt text](screenshots/ship1.png)

## 2. ShipmentLine Model

- Created the `ShipmentLine` model.
- Mapped it to the `shipment_line` database table.
- Added the following fields:
  - `ship_id` – Shipment reference (Foreign Key).
  - `serial_no` – Finished goods serial reference (nullable).
  - `lot_id` – Lot reference (nullable).
  - `qty` – Shipped quantity (Numeric 12,3).

![alt text](screenshots/ship1.png)