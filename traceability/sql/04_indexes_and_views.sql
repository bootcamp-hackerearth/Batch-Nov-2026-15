-- S2-T24: Performance Indexes and Inventory View for mfg_cp03_db
USE mfg_cp03_db;

CREATE INDEX idx_lot_status_item ON lot(status, item_id);
CREATE INDEX idx_link_parent_lot ON genealogy_link(parent_lot_id);
CREATE INDEX idx_link_child_lot ON genealogy_link(child_lot_id);
CREATE INDEX idx_link_po ON genealogy_link(po_id);
CREATE INDEX idx_link_serial ON genealogy_link(serial_no);
CREATE INDEX idx_serial_po ON serial(po_id);
CREATE INDEX idx_serial_lot ON serial(lot_id);
CREATE INDEX idx_shipline_ship ON shipment_line(ship_id);
CREATE INDEX idx_shipline_serial ON shipment_line(serial_no);
CREATE INDEX idx_shipline_lot ON shipment_line(lot_id);

CREATE OR REPLACE VIEW v_lot_inventory_summary AS
SELECT
    item_id,
    status,
    COUNT(*) AS lot_count,
    SUM(quantity) AS total_quantity
FROM lot
GROUP BY item_id, status;

SELECT * FROM v_lot_inventory_summary;
