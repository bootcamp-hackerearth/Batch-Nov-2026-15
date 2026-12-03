# Lot & Production Order Models

Created Python classes to model the following entities from the Technical Design Document (TDD):

### 1. Lot Class

Represents lots of raw materials, components, and finished goods.

### Lot Class
![Lot Class Screenshot](screenshots/model.png)

**Fields:**
- lot_id
- item_id
- lot_number
- quantity
- unit
- status
- supplier_id
- supplier_lot_no
- received_at

**Purpose:**
Used to store and track inventory lots throughout the production process.

---

### 2. ProductionOrder Class

Represents manufacturing orders for producing finished goods.

![Production Order Screenshot](screenshots/product.png)

**Fields:**
- po_id
- item_id
- qty_planned
- qty_good
- started_at
- finished_at

**Purpose:**
Used to track production activities, planned quantity, and completed output.

---
- Lot and Production Order models form the foundation for traceability and genealogy tracking.
---