
from datetime import datetime, timezone
from decimal import Decimal

from lots.lots import Lot, GenealogyLink
from production.consume import Consumption
from serials.serial import SerialNumber
from shipments.ship import Shipment, ShipmentItem

from trace.backward import backward_trace
from trace.forward import forward_trace
from trace.recall import recall_scope


# Create lots
now = datetime.now(timezone.utc)

lot_a = Lot(
    "RAW-001", "LOT-A", 90, "KG", now,
    supplier_id="SUP-01"
)

finished_lot = Lot(
    "PROD-001", "LOT-F", 1, "PCS", now
)

lots = [lot_a, finished_lot]

# Create serial number
serial = SerialNumber(
    "S1",
    "PROD-001",
    finished_lot.lot_id,
    "PO-001"
)

serials = [serial]

# Record material consumption
consumption = Consumption(
    "PO-001",
    10,
    lot_a.lot_id,
    Decimal("10"),
    now
)

consumptions = [consumption]

# Create shipment
shipment = Shipment("CUST-001", now)

shipment_item = ShipmentItem(
    shipment.shipment_id,
    serial_number="S1"
)

shipments = [shipment]
shipment_items = [shipment_item]

# No split or merge in this example
genealogy_links = []


# Test backward trace
backward = backward_trace(
    "S1",
    lots,
    genealogy_links,
    consumptions,
    serials
)

print("\nBACKWARD TRACE")
print("Production Orders:", backward["production_orders"])
print("Component Lots:", [
    lot.lot_number for lot in backward["component_lots"]
])


# Test forward trace
forward = forward_trace(
    lot_a.lot_id,
    lots,
    genealogy_links,
    consumptions,
    serials,
    shipment_items,
    shipments
)

print("\nFORWARD TRACE")
print("Production Orders:", forward["production_orders"])
print("Serials:", forward["serials"])
print("Customers:", forward["customers"])


# Test recall scope
recall = recall_scope(
    lot_a.lot_id,
    lots,
    genealogy_links,
    consumptions,
    serials,
    shipment_items,
    shipments
)

print("\nRECALL SCOPE")
print("Serials:", recall["serials"])
print("Shipments:", recall["shipments"])
print("Customers:", recall["customers"])
print("In Stock:", recall["in_stock_qty"])
