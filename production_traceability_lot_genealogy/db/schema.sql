-- MFG-CP-03: Production Traceability & Lot Genealogy
-- S2-T03: Core tables (lot, production_order)

CREATE DATABASE IF NOT EXISTS mfg_traceability;
USE mfg_traceability;

-- 1. Lot Master Table (F-01, R-01, R-03)
CREATE TABLE IF NOT EXISTS lot (
    lot_id          INT AUTO_INCREMENT PRIMARY KEY,
    item_id         INT NOT NULL,
    lot_number      VARCHAR(64) NOT NULL,
    quantity        DECIMAL(12, 3) NOT NULL,
    unit            VARCHAR(16) NOT NULL,
    status          VARCHAR(20) NOT NULL DEFAULT 'available',
    supplier_id     INT NOT NULL,
    supplier_lot_no VARCHAR(64) NULL,
    received_at     DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,

    -- R-03: Lot number is unique per item and supplier
    CONSTRAINT uq_lot_item_supplier UNIQUE (item_id, supplier_id, lot_number),
    -- R-01: Non-negative quantity & valid status
    CONSTRAINT ck_lot_quantity_non_negative CHECK (quantity >= 0),
    CONSTRAINT ck_lot_status_valid CHECK (status IN ('available', 'hold', 'released', 'consumed'))
);

-- 2. Production Order Table
CREATE TABLE IF NOT EXISTS production_order (
    po_id        INT AUTO_INCREMENT PRIMARY KEY,
    item_id      INT NOT NULL,
    qty_planned  DECIMAL(12, 3) NOT NULL,
    qty_good     DECIMAL(12, 3) NOT NULL DEFAULT 0,
    started_at   DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    finished_at  DATETIME NULL,

    CONSTRAINT ck_po_qty_planned_positive CHECK (qty_planned > 0),
    CONSTRAINT ck_po_qty_good_non_negative CHECK (qty_good >= 0)
);