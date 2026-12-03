## F-06 Backward Trace & F-07 Recall Scope

### Overview

Traceability enables tracking material movement throughout the manufacturing process. It supports genealogy tracking, quality investigations, compliance requirements, and product recall management.

---

# F-06: Backward Trace

## Purpose

Backward Trace starts from a finished goods lot or serial number and traces back through all consumed component lots and production orders until reaching the raw material level.

## Key Concepts

- Genealogy links connect parent lots and child lots.
- A queue is used for traversal.
- A visited set prevents duplicate processing.
- Production orders used during manufacturing are collected.
- The trace continues recursively until no more parent lots are found.

## Logic Flow

```text
Serial / Finished Lot
        ↓
    Child Lot
        ↓
 Component Lot
        ↓
 Raw Material Lot
```

## Implementation Steps

1. Accept a serial number or finished lot.
2. Initialize queue with the starting node.
3. Process nodes one by one.
4. Find genealogy records where the node is the child.
5. Collect:
   - Parent lots
   - Production orders
6. Add parent lots to the queue.
7. Continue until all genealogy paths are explored.
8. Return related lots and production orders.

## Example

```text
Serial: S1001

S1001
 ↓
FG001
 ↓
COMP001
 ↓
RM001
```

Output:

```python
{
    "lots": ["FG001", "COMP001", "RM001"],
    "production_orders": ["PO101", "PO102"]
}
```
---

# F-07: Recall Scope

## Purpose

Recall Scope identifies all products, shipments, and customers affected by a defective lot.

## Key Concepts

- Uses Forward Trace results.
- Determines affected serial numbers.
- Finds shipment records for impacted products.
- Calculates remaining inventory available in stock.

## Logic Flow

```text
Affected Lot
      ↓
Forward Trace
      ↓
Finished Lots
      ↓
Serial Numbers
      ↓
Shipments
      ↓
Customers
```

## Implementation Steps

1. Accept a lot number.
2. Execute forward trace.
3. Collect affected lots.
4. Collect affected serial numbers.
5. Query shipment records.
6. Identify customers receiving affected products.
7. Calculate available stock quantity.
8. Generate recall report.

## Example

```text
Input Lot: LOT001
```

Forward Trace:

```text
LOT001
 ↓
FG001
 ↓
S1001
S1002
 ↓
Shipment SH001
 ↓
Customer ABC Ltd
```

Recall Output:

```python
{
    "recall_serials": ["S1001", "S1002"],
    "shipments": ["SH001"],
    "in_stock_qty": 25
}
```