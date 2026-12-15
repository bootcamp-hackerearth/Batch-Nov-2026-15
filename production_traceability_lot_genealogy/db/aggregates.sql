-- MFG-CP-03: Production Traceability & Lot Genealogy
-- S2-T18: Aggregate, Grouping, HAVING, and CASE Reporting Queries

USE mfg_traceability;

-- 1. Warehouse inventory summary by lot status
SELECT
    status,
    COUNT(*) AS lot_count,
    SUM(quantity) AS total_quantity,
    ROUND(AVG(quantity), 2) AS avg_quantity,
    MIN(quantity) AS min_quantity,
    MAX(quantity) AS max_quantity
FROM lot
GROUP BY status
ORDER BY total_quantity DESC;

-- 2. Available inventory per item_id (only items with stock > 0 via HAVING)
SELECT
    item_id,
    COUNT(*) AS available_lots,
    SUM(quantity) AS available_qty
FROM lot
WHERE status = 'available'
GROUP BY item_id
HAVING SUM(quantity) > 0
ORDER BY item_id ASC;

-- 3. Supplier material summary (suppliers with more than 1 lot received)
SELECT
    supplier_id,
    COUNT(*) AS total_lots,
    SUM(quantity) AS remaining_qty,
    MIN(received_at) AS first_received,
    MAX(received_at) AS last_received
FROM lot
GROUP BY supplier_id
HAVING COUNT(*) > 1
ORDER BY total_lots DESC;

-- 4. Production order yield and status classification using CASE
SELECT
    po_id,
    item_id,
    qty_planned,
    qty_good,
    ROUND((qty_good / qty_planned) * 100, 1) AS yield_pct,
    CASE
        WHEN finished_at IS NOT NULL THEN 'completed'
        WHEN qty_good > 0 THEN 'in_progress'
        ELSE 'not_started'
    END AS po_status
FROM production_order
ORDER BY po_id ASC;

-- 5. Count of production orders by CASE status
SELECT
    CASE
        WHEN finished_at IS NOT NULL THEN 'completed'
        WHEN qty_good > 0 THEN 'in_progress'
        ELSE 'not_started'
    END AS po_status,
    COUNT(*) AS order_count,
    SUM(qty_planned) AS total_planned,
    SUM(qty_good) AS total_good
FROM production_order
GROUP BY po_status;

-- 6. Genealogy ledger activity breakdown by link_type
SELECT
    link_type,
    COUNT(*) AS event_count,
    SUM(qty) AS total_qty_moved,
    MIN(created_at) AS first_event,
    MAX(created_at) AS last_event
FROM genealogy_link
GROUP BY link_type
ORDER BY event_count DESC;

-- 7. Quality hold summary (active vs. released holds via conditional aggregation)
SELECT
    COUNT(*) AS total_holds,
    SUM(CASE WHEN released_at IS NULL THEN 1 ELSE 0 END) AS active_holds,
    SUM(CASE WHEN released_at IS NOT NULL THEN 1 ELSE 0 END) AS released_holds
FROM hold;

-- 8. Serial inventory breakdown by status
SELECT
    status,
    COUNT(*) AS serial_count
FROM serial
GROUP BY status
ORDER BY serial_count DESC;

-- 9. Shipment dispatch summary per shipment
SELECT
    s.ship_id,
    s.customer_id,
    COUNT(sl.line_id) AS line_count,
    SUM(sl.qty) AS total_shipped_qty
FROM shipment s
INNER JOIN shipment_line sl ON s.ship_id = sl.ship_id
GROUP BY s.ship_id, s.customer_id
ORDER BY s.ship_id ASC;

-- 10. Lot inventory health dashboard (conditional aggregation per item)
SELECT
    item_id,
    COUNT(*) AS total_lots,
    SUM(CASE WHEN status = 'available' THEN quantity ELSE 0 END) AS available_qty,
    SUM(CASE WHEN status = 'hold' THEN quantity ELSE 0 END) AS held_qty,
    SUM(CASE WHEN status = 'consumed' THEN 1 ELSE 0 END) AS consumed_lot_count
FROM lot
GROUP BY item_id
ORDER BY item_id ASC;