# Serial and Genealogy Models

## 1. Serial Model

![alt text](screenshots/serial.png)

- Created the `Serial` model.
- Mapped it to the `serial` database table.
- Added the following fields:
  - `serial_no` – Primary key.
  - `item_id` – Finished product item ID.
  - `po_id` – Production order reference (Foreign Key).
  - `produced_at` – Production date and time.
  - `status` – Serial status (produced, shipped, scrapped).

## 2. GenealogyLink Model

![alt text](screenshots/genealogy.png)

- Created the `GenealogyLink` model.
- Mapped it to the `genealogy_link` database table.
- Added the following fields:
  - `link_id` – Primary key (UUID).
  - `link_type` – Operation type (consume, split, merge, pack, ship).
  - `parent_lot_id` – Parent lot reference.
  - `child_lot_id` – Child lot reference.
  - `po_id` – Production order reference.
  - `operation_seq` – Operation sequence number.
  - `serial_no` – Finished goods serial reference.
  - `qty` – Operation quantity.
  - `created_at` – Record creation timestamp.