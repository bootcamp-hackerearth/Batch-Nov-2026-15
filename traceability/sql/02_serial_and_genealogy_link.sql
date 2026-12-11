-- S2-T06: MySQL DDL for serial and genealogy_link (MFG-CP-03)
USE mfg_cp03_db;

DROP TABLE IF EXISTS shipment_line;
DROP TABLE IF EXISTS genealogy_link;
DROP TABLE IF EXISTS serial;

CREATE TABLE serial (
    serial_no VARCHAR(60) PRIMARY KEY,
    item_id VARCHAR(50) NOT NULL,
    po_id VARCHAR(36) NOT NULL,
    lot_id VARCHAR(36) NULL,
    produced_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    status VARCHAR(20) NOT NULL DEFAULT 'produced',
    CONSTRAINT fk_serial_po FOREIGN KEY (po_id) REFERENCES production_order(po_id) ON DELETE RESTRICT,
    CONSTRAINT fk_serial_lot FOREIGN KEY (lot_id) REFERENCES lot(lot_id) ON DELETE RESTRICT,
    CONSTRAINT chk_serial_status CHECK (status IN ('produced', 'in_stock', 'shipped', 'recalled', 'scrapped'))
);

CREATE TABLE genealogy_link (
    link_id VARCHAR(36) PRIMARY KEY,
    link_type VARCHAR(20) NOT NULL,
    parent_lot_id VARCHAR(36) NULL,
    child_lot_id VARCHAR(36) NULL,
    po_id VARCHAR(36) NULL,
    operation_seq INT NULL,
    serial_no VARCHAR(60) NULL,
    qty DECIMAL(12, 3) NOT NULL,
    reason VARCHAR(255) NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_link_parent_lot FOREIGN KEY (parent_lot_id) REFERENCES lot(lot_id) ON DELETE RESTRICT,
    CONSTRAINT fk_link_child_lot FOREIGN KEY (child_lot_id) REFERENCES lot(lot_id) ON DELETE RESTRICT,
    CONSTRAINT fk_link_po FOREIGN KEY (po_id) REFERENCES production_order(po_id) ON DELETE RESTRICT,
    CONSTRAINT fk_link_serial FOREIGN KEY (serial_no) REFERENCES serial(serial_no) ON DELETE RESTRICT,
    CONSTRAINT chk_link_type CHECK (link_type IN ('consume', 'split', 'merge', 'pack', 'ship', 'correction')),
    CONSTRAINT chk_link_qty_positive CHECK (qty > 0)
);
