USE mfg_traceability;

-- 1. INNER JOIN: serials with their production order details
SELECT
    s.serial_no,
    s.item_id,
    s.status AS serial_status,
    po.po_id,
    po.qty_planned,
    po.qty_good,
    po.finished_at
FROM serial s
INNER JOIN production_order po ON s.po_id = po.po_id
ORDER BY s.produced_at DESC;

-- 2. LEFT JOIN: all lots with any active quality hold
SELECT
    l.lot_id,
    l.lot_number,
    l.quantity,
    l.status,
    h.hold_id,
    h.reason AS active_hold_reason,
    h.placed_at
FROM lot l
LEFT JOIN hold h
    ON l.lot_id = h.lot_id
    AND h.released_at IS NULL
ORDER BY l.received_at ASC, l.lot_id ASC;

-- 3. LEFT JOIN ... IS NULL: lots never consumed in production
SELECT
    l.lot_id,
    l.lot_number,
    l.quantity,
    l.status
FROM lot l
LEFT JOIN genealogy_link gl
    ON l.lot_id = gl.parent_lot_id
    AND gl.link_type = 'CONSUMPTION'
WHERE gl.link_id IS NULL
ORDER BY l.received_at ASC, l.lot_id ASC;

-- 4. SELF JOIN via genealogy_link: parent-to-child lot splits and merges
SELECT
    gl.link_id,
    gl.link_type,
    p.lot_number AS parent_lot,
    c.lot_number AS child_lot,
    gl.qty,
    gl.created_at
FROM genealogy_link gl
INNER JOIN lot p ON gl.parent_lot_id = p.lot_id
INNER JOIN lot c ON gl.child_lot_id = c.lot_id
WHERE gl.link_type IN ('SPLIT', 'MERGE')
ORDER BY gl.created_at ASC, gl.link_id ASC;

-- 5. Multi-table JOIN: shipment dispatch details with serials and lots
SELECT
    sh.ship_id,
    sh.customer_id,
    sh.ship_date,
    sl.line_id,
    sl.qty,
    l.lot_number,
    s.serial_no,
    s.status AS serial_status
FROM shipment sh
INNER JOIN shipment_line sl ON sh.ship_id = sl.ship_id
LEFT JOIN lot l ON sl.lot_id = l.lot_id
LEFT JOIN serial s ON sl.serial_no = s.serial_no
ORDER BY sh.ship_date DESC, sl.line_id ASC;

-- 6. End-to-end forward traceability: raw lot -> PO -> serial -> customer shipment
SELECT
    l.lot_number AS raw_lot,
    gl.qty AS consumed_qty,
    po.po_id,
    s.serial_no,
    sh.ship_id,
    sh.customer_id,
    sh.ship_date
FROM lot l
INNER JOIN genealogy_link gl
    ON l.lot_id = gl.parent_lot_id
    AND gl.link_type = 'CONSUMPTION'
INNER JOIN production_order po ON gl.po_id = po.po_id
LEFT JOIN serial s ON po.po_id = s.po_id
LEFT JOIN shipment_line sl ON s.serial_no = sl.serial_no
LEFT JOIN shipment sh ON sl.ship_id = sh.ship_id
ORDER BY l.received_at ASC, l.lot_id ASC, po.po_id ASC, s.serial_no ASC;