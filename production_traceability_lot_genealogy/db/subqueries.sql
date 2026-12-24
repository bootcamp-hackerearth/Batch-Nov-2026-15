USE mfg_traceability;

-- 1. Scalar subquery in WHERE: lots with quantity above the warehouse average
SELECT
    lot_id,
    lot_number,
    item_id,
    quantity,
    status
FROM lot
WHERE quantity > (
    SELECT AVG(quantity)
    FROM lot
)
ORDER BY quantity DESC, received_at ASC, lot_id ASC;

-- 2. IN subquery: lots consumed in at least one production order
SELECT
    lot_id,
    lot_number,
    item_id,
    quantity,
    status
FROM lot
WHERE lot_id IN (
    SELECT parent_lot_id
    FROM genealogy_link
    WHERE link_type = 'CONSUMPTION'
      AND parent_lot_id IS NOT NULL
)
ORDER BY received_at ASC, lot_id ASC;

-- 3. Correlated EXISTS: lots with an active (unreleased) quality hold
SELECT
    l.lot_id,
    l.lot_number,
    l.item_id,
    l.status
FROM lot l
WHERE EXISTS (
    SELECT 1
    FROM hold h
    WHERE h.lot_id = l.lot_id
      AND h.released_at IS NULL
)
ORDER BY l.received_at ASC, l.lot_id ASC;

-- 4. Correlated NOT EXISTS: lots never consumed in production
SELECT
    l.lot_id,
    l.lot_number,
    l.quantity,
    l.status
FROM lot l
WHERE NOT EXISTS (
    SELECT 1
    FROM genealogy_link gl
    WHERE gl.parent_lot_id = l.lot_id
      AND gl.link_type = 'CONSUMPTION'
)
ORDER BY l.received_at ASC, l.lot_id ASC;

-- 5. Correlated comparison: lots with quantity at or above their own item's average
SELECT
    l.lot_id,
    l.item_id,
    l.lot_number,
    l.quantity
FROM lot l
WHERE l.quantity >= (
    SELECT AVG(l2.quantity)
    FROM lot l2
    WHERE l2.item_id = l.item_id
)
ORDER BY l.item_id ASC, l.quantity DESC;

-- 6. Scalar subquery in SELECT: production orders with their produced serial count
SELECT
    po.po_id,
    po.item_id,
    po.qty_planned,
    po.qty_good,
    (
        SELECT COUNT(*)
        FROM serial s
        WHERE s.po_id = po.po_id
    ) AS serial_count
FROM production_order po
ORDER BY po.po_id ASC;

-- 7. Derived table in FROM: suppliers with total remaining stock above 50 kg
SELECT
    supplier_stock.supplier_id,
    supplier_stock.lot_count,
    supplier_stock.total_qty
FROM (
    SELECT
        supplier_id,
        COUNT(*) AS lot_count,
        SUM(quantity) AS total_qty
    FROM lot
    GROUP BY supplier_id
) AS supplier_stock
WHERE supplier_stock.total_qty > 50
ORDER BY supplier_stock.total_qty DESC;