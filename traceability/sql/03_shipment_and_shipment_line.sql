-- S2-T09: MySQL DDL for shipment and shipment_line (MFG-CP-03)
USE mfg_cp03_db;

DROP TABLE IF EXISTS shipment_line;
DROP TABLE IF EXISTS shipment;

CREATE TABLE shipment (
    ship_id VARCHAR(36) PRIMARY KEY,
    customer_id VARCHAR(50) NOT NULL,
    ship_date DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE shipment_line (
    line_id INT AUTO_INCREMENT PRIMARY KEY,
    ship_id VARCHAR(36) NOT NULL,
    serial_no VARCHAR(60) NULL,
    lot_id VARCHAR(36) NULL,
    qty DECIMAL(12, 3) NOT NULL,
    CONSTRAINT fk_shipline_shipment FOREIGN KEY (ship_id) REFERENCES shipment(ship_id) ON DELETE RESTRICT,
    CONSTRAINT fk_shipline_serial FOREIGN KEY (serial_no) REFERENCES serial(serial_no) ON DELETE RESTRICT,
    CONSTRAINT fk_shipline_lot FOREIGN KEY (lot_id) REFERENCES lot(lot_id) ON DELETE RESTRICT,
    CONSTRAINT chk_shipline_qty_positive CHECK (qty > 0),
    CONSTRAINT chk_shipline_target_present CHECK (serial_no IS NOT NULL OR lot_id IS NOT NULL)
);

SHOW TABLES;
DESCRIBE serial;
DESCRIBE genealogy_link;
DESCRIBE shipment;
DESCRIBE shipment_line;
