-- MFG-CP-03: Production Traceability & Lot Genealogy
-- MySQL DDL aligned to TDD Section 13 UUID/TEXT types

CREATE DATABASE IF NOT EXISTS mfg_traceability
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;
USE mfg_traceability;

-- 1. Lot Master Table (F-01, R-01, R-03)
CREATE TABLE IF NOT EXISTS lot (
    lot_id          CHAR(36) NOT NULL PRIMARY KEY,
    item_id         VARCHAR(64) NOT NULL,
    lot_number      VARCHAR(64) NOT NULL,
    quantity        DECIMAL(12, 3) NOT NULL,
    unit            VARCHAR(16) NOT NULL,
    status          VARCHAR(20) NOT NULL DEFAULT 'available',
    supplier_id     VARCHAR(64) NULL,
    supplier_lot_no VARCHAR(64) NULL,
    received_at     DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT uq_lot_item_supplier UNIQUE (item_id, supplier_id, lot_number),
    CONSTRAINT ck_lot_quantity_non_negative CHECK (quantity >= 0),
    CONSTRAINT ck_lot_status_valid CHECK (status IN ('available', 'hold', 'released', 'consumed'))
) ENGINE=InnoDB;

-- 2. Production Order Table
CREATE TABLE IF NOT EXISTS production_order (
    po_id        VARCHAR(64) NOT NULL PRIMARY KEY,
    item_id      VARCHAR(64) NOT NULL,
    qty_planned  DECIMAL(12, 3) NOT NULL,
    qty_good     DECIMAL(12, 3) NOT NULL DEFAULT 0,
    started_at   DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    finished_at  DATETIME NULL,

    CONSTRAINT ck_po_qty_planned_positive CHECK (qty_planned > 0),
    CONSTRAINT ck_po_qty_good_non_negative CHECK (qty_good >= 0)
) ENGINE=InnoDB;

-- 3. Serial Table (F-02, R-08)
CREATE TABLE IF NOT EXISTS serial (
    serial_no    VARCHAR(64) NOT NULL PRIMARY KEY,
    item_id      VARCHAR(64) NOT NULL,
    po_id        VARCHAR(64) NOT NULL,
    produced_at  DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    status       VARCHAR(20) NOT NULL DEFAULT 'produced',

    CONSTRAINT fk_serial_po FOREIGN KEY (po_id)
        REFERENCES production_order (po_id) ON DELETE RESTRICT,
    CONSTRAINT ck_serial_status_valid CHECK (status IN ('produced', 'shipped', 'recalled', 'scrapped'))
) ENGINE=InnoDB;

-- 4. Append-Only Genealogy Link Table (F-03, F-04, R-04)
CREATE TABLE IF NOT EXISTS genealogy_link (
    link_id        CHAR(36) NOT NULL PRIMARY KEY,
    link_type      VARCHAR(20) NOT NULL,
    parent_lot_id  CHAR(36) NULL,
    child_lot_id   CHAR(36) NULL,
    po_id          VARCHAR(64) NULL,
    operation_seq  INT NULL,
    serial_no      VARCHAR(64) NULL,
    qty            DECIMAL(12, 3) NOT NULL,
    created_at     DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    reason         VARCHAR(255) NULL,

    CONSTRAINT fk_genealogy_parent_lot FOREIGN KEY (parent_lot_id)
        REFERENCES lot (lot_id) ON DELETE RESTRICT,
    CONSTRAINT fk_genealogy_child_lot FOREIGN KEY (child_lot_id)
        REFERENCES lot (lot_id) ON DELETE RESTRICT,
    CONSTRAINT fk_genealogy_po FOREIGN KEY (po_id)
        REFERENCES production_order (po_id) ON DELETE RESTRICT,
    CONSTRAINT fk_genealogy_serial FOREIGN KEY (serial_no)
        REFERENCES serial (serial_no) ON DELETE RESTRICT,
    CONSTRAINT ck_genealogy_link_type CHECK (
        link_type IN ('CONSUMPTION', 'PRODUCE', 'SPLIT', 'MERGE', 'SHIP', 'CORRECTION')
    )
) ENGINE=InnoDB;

-- 5. Shipment Header Table (F-05)
CREATE TABLE IF NOT EXISTS shipment (
    ship_id      VARCHAR(64) NOT NULL PRIMARY KEY,
    customer_id  VARCHAR(64) NOT NULL,
    ship_date    DATE NOT NULL
) ENGINE=InnoDB;

-- 6. Shipment Line Table (F-05, R-01)
CREATE TABLE IF NOT EXISTS shipment_line (
    line_id      CHAR(36) NOT NULL PRIMARY KEY,
    ship_id      VARCHAR(64) NOT NULL,
    lot_id       CHAR(36) NULL,
    serial_no    VARCHAR(64) NULL,
    qty          DECIMAL(12, 3) NOT NULL,

    CONSTRAINT fk_shipline_shipment FOREIGN KEY (ship_id)
        REFERENCES shipment (ship_id) ON DELETE CASCADE,
    CONSTRAINT fk_shipline_lot FOREIGN KEY (lot_id)
        REFERENCES lot (lot_id) ON DELETE RESTRICT,
    CONSTRAINT fk_shipline_serial FOREIGN KEY (serial_no)
        REFERENCES serial (serial_no) ON DELETE RESTRICT,
    CONSTRAINT ck_shipline_qty_positive CHECK (qty > 0),
    CONSTRAINT ck_shipline_lot_or_serial CHECK (lot_id IS NOT NULL OR serial_no IS NOT NULL)
) ENGINE=InnoDB;

-- 7. Quality Hold Table (F-08, R-02)
CREATE TABLE IF NOT EXISTS hold (
    hold_id      CHAR(36) NOT NULL PRIMARY KEY,
    lot_id       CHAR(36) NOT NULL,
    reason       VARCHAR(255) NOT NULL,
    placed_at    DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    released_at  DATETIME NULL,
    released_by  VARCHAR(100) NULL,

    CONSTRAINT fk_hold_lot FOREIGN KEY (lot_id)
        REFERENCES lot (lot_id) ON DELETE RESTRICT
) ENGINE=InnoDB;

-- Indexes for fast forward/backward trace & recall queries (R-07)
CREATE INDEX idx_genealogy_parent ON genealogy_link (parent_lot_id);
CREATE INDEX idx_genealogy_child  ON genealogy_link (child_lot_id);
CREATE INDEX idx_genealogy_po     ON genealogy_link (po_id);
CREATE INDEX idx_genealogy_serial ON genealogy_link (serial_no);
CREATE INDEX idx_hold_lot         ON hold (lot_id);