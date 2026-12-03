# F-03 Consumption and F-04 Splits & Merges

## 1. F-03 – Consumption

### Concept
Consumption records the quantity of raw material used from a lot during a production order.

### Consumption Details
- `consumption_id` – Unique consumption record ID.
- `po_id` – Production order ID.
- `operation_seq` – Operation sequence number.
- `lot_id` – Lot from which material is consumed.
- `qty_used` – Quantity consumed.
- `consumed_at` – Date and time of consumption.

### Example

| Description | Quantity |
|---|---:|
| Initial lot quantity | 100 kg |
| Consumed quantity | 25 kg |
| Remaining quantity | 75 kg |

## 2. F-04 – Splits and Merges

### Concept
Lot splitting divides one parent lot into multiple child lots.

Lot merging combines multiple parent lots into one new child lot.

### Lot Split

Example:

| Lot | Quantity |
|---|---:|
| Parent LOT-001 | 100 kg |
| Child LOT-002 | 40 kg |
| Child LOT-003 | 60 kg |

**Validation Rule:**

Parent quantity must equal the total quantity of all child lots.

`100 = 40 + 60`

### Lot Merge

Example:

| Lot | Quantity |
|---|---:|
| Parent LOT-004 | 30 kg |
| Parent LOT-005 | 20 kg |
| Merged LOT-006 | 50 kg |

**Validation Rule:**

Merged quantity must equal the total quantity of all parent lots.

`50 = 30 + 20`


