
-- MFG-CP-03
-- Production Traceability and Lot Genealogy
-- PostgreSQL database schema

-- 1. Item master
CREATE TABLE IF NOT EXISTS item (
    item_id TEXT PRIMARY KEY,
    item_type TEXT NOT NULL
        CHECK (item_type IN ('COMPONENT', 'FINISHED_PRODUCT'))
);

-- 2. Lot master
CREATE TABLE IF NOT EXISTS lot (
    lot_id UUID PRIMARY KEY,
    item_id TEXT NOT NULL REFERENCES item(item_id),
    lot_number TEXT NOT NULL,
    quantity NUMERIC(12,3) NOT NULL CHECK (quantity >= 0),
    unit TEXT NOT NULL,
    received_at TIMESTAMPTZ NOT NULL,
    supplier_id TEXT,
    supplier_lot_no TEXT,
    status TEXT NOT NULL DEFAULT 'available'
        CHECK (status IN ('available', 'hold', 'released', 'consumed'))
);

-- R-03: Lot number unique per item and supplier.
CREATE UNIQUE INDEX IF NOT EXISTS uq_lot_item_supplier_number
ON lot (item_id, COALESCE(supplier_id, ''), lot_number);

-- 3. Production orders
CREATE TABLE IF NOT EXISTS production_order (
    po_id TEXT PRIMARY KEY,
    item_id TEXT NOT NULL REFERENCES item(item_id),
    qty_planned NUMERIC(12,3) NOT NULL CHECK (qty_planned > 0),
    qty_good NUMERIC(12,3) NOT NULL DEFAULT 0 CHECK (qty_good >= 0),
    started_at TIMESTAMPTZ,
    finished_at TIMESTAMPTZ
);

-- 4. Finished product serial numbers
CREATE TABLE IF NOT EXISTS serial (
    serial_no TEXT PRIMARY KEY,
    item_id TEXT NOT NULL REFERENCES item(item_id),
    po_id TEXT NOT NULL REFERENCES production_order(po_id),
    produced_at TIMESTAMPTZ NOT NULL,
    status TEXT NOT NULL DEFAULT 'produced'
        CHECK (status IN ('produced', 'shipped', 'scrapped'))
);

-- 5. Genealogy links
-- Records consumption, split, merge, pack and ship relationships.
CREATE TABLE IF NOT EXISTS genealogy_link (
    reason TEXT,
    link_id UUID PRIMARY KEY,
    link_type TEXT NOT NULL
        CHECK (link_type IN (
            'consume', 'split', 'merge', 'pack', 'ship'
        )),
    parent_lot_id UUID REFERENCES lot(lot_id),
    child_lot_id UUID REFERENCES lot(lot_id),
    po_id TEXT REFERENCES production_order(po_id),
    operation_seq INTEGER,
    serial_no TEXT REFERENCES serial(serial_no),
    qty NUMERIC(12,3) NOT NULL CHECK (qty > 0),
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- 6. Shipment master
CREATE TABLE IF NOT EXISTS shipment (
    ship_id TEXT PRIMARY KEY,
    customer_id TEXT NOT NULL,
    ship_date DATE NOT NULL
);

-- 7. Shipment lines
CREATE TABLE IF NOT EXISTS shipment_line (
    line_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    ship_id TEXT NOT NULL REFERENCES shipment(ship_id),
    serial_no TEXT REFERENCES serial(serial_no),
    lot_id UUID REFERENCES lot(lot_id),
    qty NUMERIC(12,3) NOT NULL CHECK (qty > 0),

    CHECK (
        (serial_no IS NOT NULL AND lot_id IS NULL)
        OR
        (serial_no IS NULL AND lot_id IS NOT NULL)
    )
);

-- 8. Indexes for traceability queries
CREATE INDEX IF NOT EXISTS idx_genealogy_parent
ON genealogy_link(parent_lot_id);

CREATE INDEX IF NOT EXISTS idx_genealogy_child
ON genealogy_link(child_lot_id);

CREATE INDEX IF NOT EXISTS idx_genealogy_po
ON genealogy_link(po_id);

CREATE INDEX IF NOT EXISTS idx_genealogy_serial
ON genealogy_link(serial_no);

CREATE INDEX IF NOT EXISTS idx_serial_po
ON serial(po_id);

CREATE INDEX IF NOT EXISTS idx_shipment_line_lot
ON shipment_line(lot_id);

CREATE INDEX IF NOT EXISTS idx_shipment_line_serial
ON shipment_line(serial_no);

-- R-04: Prevent modification or deletion of genealogy records.
CREATE OR REPLACE FUNCTION prevent_genealogy_link_modification()
RETURNS TRIGGER AS $$
BEGIN
    RAISE EXCEPTION
        'Genealogy records are append-only. Insert a correction row instead.';
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trg_genealogy_link_append_only
ON genealogy_link;

CREATE TRIGGER trg_genealogy_link_append_only
BEFORE UPDATE OR DELETE ON genealogy_link
FOR EACH ROW
EXECUTE FUNCTION prevent_genealogy_link_modification();