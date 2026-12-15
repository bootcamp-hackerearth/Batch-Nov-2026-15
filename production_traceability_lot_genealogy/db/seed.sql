-- MFG-CP-03: Production Traceability & Lot Genealogy
-- S2-T15: Idempotent Seed Data for mfg_traceability

USE mfg_traceability;

SET FOREIGN_KEY_CHECKS = 0;
TRUNCATE TABLE hold;
TRUNCATE TABLE shipment_line;
TRUNCATE TABLE shipment;
TRUNCATE TABLE genealogy_link;
TRUNCATE TABLE serial;
TRUNCATE TABLE production_order;
TRUNCATE TABLE lot;
SET FOREIGN_KEY_CHECKS = 1;

-- 1. Lots (Raw materials + split child lots)
INSERT INTO lot (lot_id, item_id, lot_number, quantity, unit, status, supplier_id, supplier_lot_no, received_at) VALUES
    (1, 101, 'LOT-RAW-001', 100.000, 'kg', 'available', 10, 'SUP-10-A1', '2026-12-01 09:00:00'),
    (2, 101, 'LOT-RAW-002',  50.000, 'kg', 'hold',      10, 'SUP-10-A2', '2026-12-02 10:30:00'),
    (3, 102, 'LOT-RAW-003',   0.000, 'kg', 'consumed',  20, 'SUP-20-B1', '2026-12-03 08:15:00'),
    (4, 102, 'LOT-SPL-004',  60.000, 'kg', 'available', 20, 'SUP-20-B1', '2026-12-04 11:00:00'),
    (5, 102, 'LOT-SPL-005',  40.000, 'kg', 'available', 20, 'SUP-20-B1', '2026-12-04 11:00:00');

-- 2. Production Orders
INSERT INTO production_order (po_id, item_id, qty_planned, qty_good, started_at, finished_at) VALUES
    (100, 201, 50.000, 48.000, '2026-12-05 08:00:00', '2026-12-05 16:30:00'),
    (101, 201, 30.000, 10.000, '2026-12-06 09:00:00', NULL);

-- 3. Serials produced by PO 100
INSERT INTO serial (serial_no, item_id, po_id, produced_at, status) VALUES
    ('PROD-20261205-000001-3', 201, 100, '2026-12-05 14:00:00', 'shipped'),
    ('PROD-20261205-000002-1', 201, 100, '2026-12-05 14:15:00', 'produced');

-- 4. Append-Only Genealogy Links (SPLIT, CONSUMPTION, PRODUCE, SHIP)
INSERT INTO genealogy_link (link_type, parent_lot_id, child_lot_id, po_id, operation_seq, serial_no, qty, created_at, reason) VALUES
    ('SPLIT',       3,    4,    NULL, 0,  NULL,                     60.000, '2026-12-04 11:00:00', NULL),
    ('SPLIT',       3,    5,    NULL, 0,  NULL,                     40.000, '2026-12-04 11:00:00', NULL),
    ('CONSUMPTION', 1,    NULL, 100,  10, NULL,                     25.000, '2026-12-05 09:00:00', NULL),
    ('PRODUCE',     NULL, NULL, 100,  20, 'PROD-20261205-000001-3',  1.000, '2026-12-05 14:00:00', NULL),
    ('SHIP',        NULL, NULL, NULL, 0,  'PROD-20261205-000001-3',  1.000, '2026-12-06 12:00:00', NULL);

-- 5. Shipments & Shipment Lines
INSERT INTO shipment (ship_id, customer_id, ship_date) VALUES
    (501, 1001, '2026-12-06 12:00:00');

INSERT INTO shipment_line (ship_id, lot_id, serial_no, qty) VALUES
    (501, NULL, 'PROD-20261205-000001-3', 1.000);

-- 6. Quality Holds (Active hold on LOT-RAW-002)
INSERT INTO hold (lot_id, reason, placed_at, released_at, released_by) VALUES
    (2, 'Pending incoming QA moisture test', '2026-12-02 11:00:00', NULL, NULL);