# F-05: Shipment Management

## 1. Overview

Shipment represents finished goods or lot quantities sent to a customer.

A shipment contains:
- Customer details
- Shipment date
- Shipped serial numbers or lot quantities

## 2. Database Models

### Shipment – `shipment.py`

Stores the main shipment information.

| Field | Description |
|---|---|
| ship_id | Primary key |
| customer_id | Customer reference |
| ship_date | Shipment date |

### ShipmentLine – `shipment_line.py`

Stores the items included in a shipment.

| Field | Description |
|---|---|
| line_id | Primary key |
| ship_id | Shipment reference |
| serial_no | Finished product serial number |
| lot_id | Lot reference |
| qty | Quantity shipped |

## 3. SQLAlchemy Concepts

- **Column:** Defines a database table column.
- **Primary Key:** Uniquely identifies each record.
- **Foreign Key:** Connects one table with another.
- **nullable=False:** Value is mandatory.
- **nullable=True:** Value is optional.
- **Numeric(12, 3):** Stores decimal quantities.
- **Date:** Stores shipment dates.
- **CheckConstraint:** Enforces validation rules at database level.

## 4. Shipment Examples

### Serial-wise Shipment

| ship_id | serial_no | lot_id | qty |
|---|---|---|---|
| SH001 | SN001 | NULL | 1 |
| SH001 | SN002 | NULL | 1 |

### Lot-wise Shipment

| ship_id | serial_no | lot_id | qty |
|---|---|---|---:|
| SH002 | NULL | LOT001 | 50 |
| SH002 | NULL | LOT002 | 30 |

## 5. Validation Rules

1. Every shipment must have a shipment ID.
2. Every shipment must belong to a customer.
3. Shipment date is mandatory.
4. Every shipment line must belong to a shipment.
5. A shipment line must reference either a serial number or a lot, not both.
6. Shipment quantity must be greater than zero.
7. Serial-wise shipment quantity should normally be 1.

## 6. Shipment Flow

1. Create a shipment.
2. Select the customer.
3. Enter the shipment date.
4. Add finished product serial numbers or lot quantities.
5. Validate shipment details.
6. Save shipment information in the database.