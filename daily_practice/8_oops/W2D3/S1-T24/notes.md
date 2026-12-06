# W2D3 — Project OOP Lot Hierarchy Notes (`S1-T24`)

## How the 4 Pillars of OOP Power `traceability/models/lot_models.py`
- **Abstraction (`BaseLot(ABC)`):** Defines the shared blueprint for all factory lots and forces every subclass to implement `describe()` via `@abstractmethod`.
- **Encapsulation (`_qty` + `@property`):** Protects `_qty` from accidental negative edits; setting `lot.qty = -5` raises a `ValueError` (`R-05`: No Negative Inventory).
- **Inheritance (`RawMaterialLot` & `FinishedSerialLot`):** Both child classes reuse `lot_id`, `item_id`, `qty`, `status`, `place_hold()`, and `release()` from `BaseLot` using `super().__init__()`, while adding their own fields (`supplier_id` vs `po_id` and `serial_numbers`).
- **Polymorphism (`describe()`):** Looping over a mixed list of raw and finished lots and calling `lot.describe()` runs each subclass's own formatted output automatically.