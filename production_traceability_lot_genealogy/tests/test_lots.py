
from datetime import datetime, timezone
from decimal import Decimal

from traceability.lots.models import Lot
from traceability.production.models import ProductionOrder

# Test 1: Check table names
print("Lot table:", Lot.__tablename__)
print("Production table:", ProductionOrder.__tablename__)

# Test 2: Create Lot object
lot = Lot(
    item_id="COPPER-01",
    lot_number="LOT-001",
    quantity=Decimal("100.000"),
    unit="kg",
    status="available",
    supplier_id="SUP-001",
    supplier_lot_no="SUP-LOT-001",
    received_at=datetime.now(timezone.utc)
)

# Test 3: Create ProductionOrder object
order = ProductionOrder(
    item_id="PROD-001",
    qty_planned=Decimal("100.000"),
    qty_good=Decimal("95.000")
)

# Test 4: Display object details
print("\nLot Details:")
print("Item ID:", lot.item_id)
print("Lot Number:", lot.lot_number)
print("Quantity:", lot.quantity)
print("Status:", lot.status)

print("\nProduction Order Details:")
print("Item ID:", order.item_id)
print("Planned Quantity:", order.qty_planned)
print("Good Quantity:", order.qty_good)

print("\nAll model tests passed!")
