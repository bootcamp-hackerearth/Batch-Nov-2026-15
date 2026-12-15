-- MFG-CP-03: Production Traceability & Lot Genealogy
-- S2-T15: Core DML Queries & Atomic Transactions

USE mfg_traceability;

-- 1. Available lots with stock (Filter -> Sort -> Paginate)
SELECT lot_id, lot_number, quantity, unit, status
FROM lot
WHERE status = 'available' AND quantity > 0
ORDER BY received_at DESC, lot_id ASC
LIMIT 2 OFFSET 0;

-- 2. Distinct lot statuses currently in the warehouse
SELECT DISTINCT status FROM lot;

-- 3. Open production orders (IS NULL check)
SELECT po_id, item_id, qty_planned, qty_good, started_at
FROM production_order
WHERE finished_at IS NULL;

-- 4. Active quality holds (IS NULL check)
SELECT hold_id, lot_id, reason, placed_at
FROM hold
WHERE released_at IS NULL;

-- 5. SELECT-first safe UPDATE: Release hold on LOT-RAW-002
SELECT hold_id, lot_id, released_at FROM hold WHERE hold_id = 1;
UPDATE hold
SET released_at = NOW(), released_by = 'qa_lead'
WHERE hold_id = 1;
SELECT hold_id, lot_id, released_at, released_by FROM hold WHERE hold_id = 1;

-- 6. Atomic Transaction (COMMIT): Consume 10 kg from LOT-RAW-001 for PO 101
START TRANSACTION;
INSERT INTO genealogy_link (link_type, parent_lot_id, po_id, operation_seq, qty)
VALUES ('CONSUMPTION', 1, 101, 10, 10.000);
UPDATE lot
SET quantity = quantity - 10.000
WHERE lot_id = 1;
COMMIT;

-- Verify both tables updated together (LOT-RAW-001 should now be 90.000 kg)
SELECT lot_id, lot_number, quantity, status FROM lot WHERE lot_id = 1;

-- 7. Transaction Safety Demo (ROLLBACK): Abort an accidental zero-out
START TRANSACTION;
UPDATE lot SET quantity = 0 WHERE lot_id = 1;
ROLLBACK;

-- Confirm LOT-RAW-001 is still 90.000 kg
SELECT lot_id, lot_number, quantity, status FROM lot WHERE lot_id = 1;