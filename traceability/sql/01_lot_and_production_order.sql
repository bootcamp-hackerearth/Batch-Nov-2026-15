-- S2-T03: MySQL DDL for lot and production_order (MFG-CP-03)
CREATE DATABASE IF NOT EXISTS mfg_cp03_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE mfg_cp03_db;

DROP TABLE IF EXISTS production_order;
DROP TABLE IF EXISTS lot;

-- Table 1: lot (F-01, R-01 non-negative qty, R-03 unique item+supplier+lot_number)
CREATE TABLE lot (
    lot_id VARCHAR(36) PRIMARY KEY,
    item_id VARCHAR(50) NOT NULL,
    lot_number VARCHAR(80) NOT NULL,
    quantity DECIMAL(12, 3) NOT NULL,
    unit VARCHAR(20) NOT NULL DEFAULT 'KG',
    status VARCHAR(20) NOT NULL DEFAULT 'available',
    supplier_id VARCHAR(50) NOT NULL,
    supplier_lot_no VARCHAR(80) NOT NULL,
    received_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT uq_lot_item_supplier_number UNIQUE (item_id, supplier_id, lot_number),
    CONSTRAINT chk_lot_quantity_non_negative CHECK (quantity >= 0),
    CONSTRAINT chk_lot_status CHECK (status IN ('available', 'hold', 'released', 'consumed', 'depleted'))
);

-- Table 2: production_order (F-03)
CREATE TABLE production_order (
    po_id VARCHAR(36) PRIMARY KEY,
    item_id VARCHAR(50) NOT NULL,
    qty_planned DECIMAL(12, 3) NOT NULL,
    qty_good DECIMAL(12, 3) NOT NULL DEFAULT 0,
    status VARCHAR(20) NOT NULL DEFAULT 'planned',
    started_at DATETIME NULL,
    finished_at DATETIME NULL,
    CONSTRAINT chk_po_qty_planned CHECK (qty_planned > 0),
    CONSTRAINT chk_po_qty_good CHECK (qty_good >= 0),
    CONSTRAINT chk_po_status CHECK (status IN ('planned', 'in_progress', 'completed'))
);

SHOW TABLES;
DESCRIBE lot;
DESCRIBE production_order;
