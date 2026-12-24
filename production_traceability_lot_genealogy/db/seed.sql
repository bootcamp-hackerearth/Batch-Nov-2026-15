-- MFG-CP-03: Production Traceability & Lot Genealogy
-- Idempotent seed data using valid UUID v4 values and TDD TEXT keys

USE mfg_traceability;

DELETE FROM hold;
DELETE FROM shipment_line;
DELETE FROM shipment;
DELETE FROM genealogy_link;
DELETE FROM serial;
DELETE FROM production_order;
DELETE FROM lot;

-- 1. Lots (Raw materials + split child lots)
INSERT INTO lot (lot_id, item_id, lot_number, quantity, unit, status, supplier_id, supplier_lot_no, received_at) VALUES
    ('11111111-0000-4000-8000-000000000001', 'ITEM-101', 'LOT-RAW-001', 100.000, 'kg', 'available', 'SUP-10', 'SUP-10-A1', '2026-12-01 09:00:00'),
    ('11111111-0000-4000-8000-000000000002', 'ITEM-101', 'LOT-RAW-002',  50.000, 'kg', 'hold',      'SUP-10', 'SUP-10-A2', '2026-12-02 10:30:00'),
    ('11111111-0000-4000-8000-000000000003', 'ITEM-102', 'LOT-RAW-003',   0.000, 'kg', 'consumed',  'SUP-20', 'SUP-20-B1', '2026-12-03 08:15:00'),
    ('11111111-0000-4000-8000-000000000004', 'ITEM-102', 'LOT-SPL-004',  60.000, 'kg', 'available', 'SUP-20', 'SUP-20-B1', '2026-12-04 11:00:00'),
    ('11111111-0000-4000-8000-000000000005', 'ITEM-102', 'LOT-SPL-005',  40.000, 'kg', 'available', 'SUP-20', 'SUP-20-B1', '2026-12-04 11:00:00');

-- 2. Production Orders
INSERT INTO production_order (po_id, item_id, qty_planned, qty_good, started_at, finished_at) VALUES
    ('PO-2026-001', 'ITEM-201', 50.000, 48.000, '2026-12-05 08:00:00', '2026-12-05 16:30:00'),
    ('PO-2026-002', 'ITEM-201', 30.000, 10.000, '2026-12-06 09:00:00', NULL);

-- 3. Serials produced by PO-2026-001 (check digits fixed: -9 and -0)
INSERT INTO serial (serial_no, item_id, po_id, produced_at, status) VALUES
    ('PROD-20261205-000001-9', 'ITEM-201', 'PO-2026-001', '2026-12-05 14:00:00', 'shipped'),
    ('PROD-20261205-000002-0', 'ITEM-201', 'PO-2026-001', '2026-12-05 14:15:00', 'produced');

-- 4. Append-Only Genealogy Links (SPLIT, CONSUMPTION, PRODUCE, SHIP)
INSERT INTO genealogy_link (link_id, link_type, parent_lot_id, child_lot_id, po_id, operation_seq, serial_no, qty, created_at, reason) VALUES
    ('22222222-0000-4000-8000-000000000001', 'SPLIT',       '11111111-0000-4000-8000-000000000003', '11111111-0000-4000-8000-000000000004', NULL,          NULL, NULL,                     60.000, '2026-12-04 11:00:00', NULL),
    ('22222222-0000-4000-8000-000000000002', 'SPLIT',       '11111111-0000-4000-8000-000000000003', '11111111-0000-4000-8000-000000000005', NULL,          NULL, NULL,                     40.000, '2026-12-04 11:00:00', NULL),
    ('22222222-0000-4000-8000-000000000003', 'CONSUMPTION', '11111111-0000-4000-8000-000000000001', NULL,                                   'PO-2026-001', 10,   NULL,                     25.000, '2026-12-05 09:00:00', NULL),
    ('22222222-0000-4000-8000-000000000004', 'PRODUCE',     NULL,                                   NULL,                                   'PO-2026-001', 20,   'PROD-20261205-000001-9',  1.000, '2026-12-05 14:00:00', NULL),
    ('22222222-0000-4000-8000-000000000005', 'SHIP',        NULL,                                   NULL,                                   NULL,          NULL, 'PROD-20261205-000001-9',  1.000, '2026-12-06 12:00:00', NULL);

-- 5. Shipments & Shipment Lines
INSERT INTO shipment (ship_id, customer_id, ship_date) VALUES
    ('SHIP-2026-001', 'CUST-1001', '2026-12-06');

INSERT INTO shipment_line (line_id, ship_id, lot_id, serial_no, qty) VALUES
    ('44444444-0000-4000-8000-000000000001', 'SHIP-2026-001', NULL, 'PROD-20261205-000001-9', 1.000);

-- 6. Quality Holds (Active hold on LOT-RAW-002)
INSERT INTO hold (hold_id, lot_id, reason, placed_at, released_at, released_by) VALUES
    ('33333333-0000-4000-8000-000000000001', '11111111-0000-4000-8000-000000000002', 'Pending incoming QA moisture test', '2026-12-02 11:00:00', NULL, NULL);