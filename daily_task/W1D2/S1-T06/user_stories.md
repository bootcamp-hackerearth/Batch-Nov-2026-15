# S1-T06: MFG-CP-03 User Stories & Acceptance Criteria (`F-01` – `F-08`)

## F-01: Lot Master & Production Orders
- **User Story:** As a receiving & production operator, I want to register incoming material lots and create production orders with unique identifiers so that every raw material batch and manufacturing run is uniquely tracked.
- **Acceptance Criteria:**
  - `lot_number` is enforced unique per `(item_id, supplier_id)` (`R-03`); duplicate combinations are rejected.
  - Lot quantities must be non-negative (`>= 0`), and status defaults to `available` (`R-01`).
  - Production orders record `po_id`, target `item_id`, planned quantity, and timestamps.

## F-02: Serial Number Management
- **User Story:** As a shop-floor assembly operator, I want finished units assigned validated serial numbers with a mandatory check digit so that barcode scan errors are prevented at registration.
- **Acceptance Criteria:**
  - Serial numbers follow `PROD-YYYYMMDD-NNNNNN-C` with a verified check digit (`R-08`, `T-07`).
  - Registration rejects any serial missing a check digit or failing check-digit verification.
  - Each valid serial links directly to its originating `production_order_id`.

## F-03: Production Consumption
- **User Story:** As a production operator, I want to record material lot consumption against a production order so that raw material usage is linked to finished goods.
- **Acceptance Criteria:**
  - Consuming a quantity `<= lot.qty` deducts the consumed quantity from the lot and appends a `CONSUMPTION` link to the genealogy ledger (`R-04`).
  - Consuming from a lot with status `hold` is blocked (`R-02`, `T-03`).
  - Consuming `<= 0` or more than available lot quantity raises a validation error (`R-01`).

## F-04: Lot Splits and Merges
- **User Story:** As a warehouse inventory controller, I want to split a parent lot into child lots or merge multiple source lots into a single lot so that partial batch handling preserves full genealogy.
- **Acceptance Criteria:**
  - **Split (`T-01`):** Child lot quantities sum strictly to parent lot quantity (`R-01`), parent quantity becomes `0`, and `SPLIT` genealogy links connect parent to every child.
  - **Merge (`T-02`):** Resulting merged lot quantity equals the exact sum of source lot quantities (`R-01`), and `MERGE` genealogy links connect all source lots to the target lot.
  - Lots on `hold` cannot be split or merged (`R-02`).

## F-05: Shipment Management
- **User Story:** As a dispatch coordinator, I want to record customer shipments for serialized units and lot-tracked items so that finished goods can be traced to customer destinations.
- **Acceptance Criteria:**
  - Shipment headers capture `shipment_id`, `customer_id`, and `shipped_at`, with line items referencing either `serial_no` or `lot_id` + `qty`.
  - Shipping any lot on `hold` or unlinked serial is blocked (`R-02`, `T-03`).
  - Dispatching serialized items appends `SHIPMENT` genealogy links (`R-04`) and updates serial status to `shipped`.

## F-06: Forward and Backward Traceability
- **User Story:** As a quality assurance engineer, I want to run backward traces from a finished serial/lot to raw material lots and forward traces from a suspect raw lot to all downstream serials and customer shipments within the 300-second SLA.
- **Acceptance Criteria:**
  - **Backward Trace (`T-04`):** Returns all upstream component lots, split/merge ancestors, and production orders for a given serial or lot.
  - **Forward Trace (`T-05`):** Traverses every downstream child lot, serial, and customer shipment without silent pruning (`R-05`).
  - Both queries complete within `TRACE_TIMEOUT_SECONDS = 300s` (`R-07`, `T-08`).

## F-07: Recall Scope
- **User Story:** As a quality manager, I want to generate an exact recall scope report for a defective lot so that only affected serials, customer shipments, and remaining in-stock quantities are quarantined.
- **Acceptance Criteria:**
  - Calculates `affected_lots`, `affected_serials`, `affected_shipments`, `affected_customers`, and remaining `in_stock_qty` (`T-06`).
  - Strictly excludes unaffected lots, serials, shipments, and customers (`R-06`).

## F-08: Lot Hold and Release
- **User Story:** As a quality inspector, I want to place suspect lots on quality `hold` and require authorized approval with a reason to `release` them so that non-conforming materials never enter production or shipping.
- **Acceptance Criteria:**
  - Placing a lot on `hold` records `hold_reason`, `placed_by`, and timestamp, and blocks consumption, split, merge, and shipment (`R-02`, `T-03`).
  - Releasing a lot requires `released_by` and `release_reason`, transitioning status back to `available`.