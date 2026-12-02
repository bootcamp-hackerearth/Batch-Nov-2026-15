# MFG-CP-03 — Sprint Backlog User Stories (`S1-T06`)

**Project:** Production Traceability & Lot Genealogy (`MFG-CP-03`)  
**Scope:** Functional Requirements `F-01` – `F-08` & Business Rules `R-01` – `R-08`

---

## Stakeholder Value Mapping
- **Quality Team (`F-01`, `F-03`, `F-04`, `F-06`, `F-08`):** Captures lot consumption accurately, blocks defective lots via hold/release, and traces bad components back to raw suppliers within minutes.
- **Customer Service (`F-02`, `F-05`, `F-06`):** Links every finished serial number to its customer shipment so affected orders are identified quickly.
- **Regulatory Affairs (`F-04`, `F-07`, `F-08`):** Maintains an append-only genealogy audit trail and produces exact recall scope lists without over-recalling unaffected stock.

---

## User Stories & Acceptance Criteria

### US-F01: Lot Master Creation at Goods Receipt
- **Story:** As a storekeeper, I want to record incoming material and finished goods lots with unique lot numbers, quantities, and status so that every batch is tracked from receipt (`F-01`, `R-03`).
- **Acceptance Criteria:**
  - **Given** a new receipt with `item_id`, `lot_number`, `quantity > 0`, `unit`, `supplier_id`, and `supplier_lot_no`, **when** the lot is created, **then** it is stored with a unique `lot_id`, `received_at` timestamp, and default status `available`.
  - **Given** a `lot_number` that already exists for the same `item_id` and `supplier_id`, **when** creation is attempted, **then** the system rejects it (`422`) to enforce uniqueness (`R-03`).

---

### US-F02: Finished Goods Serialization with Check Digit
- **Story:** As a production operator, I want finished goods registered with a validated serial number format so that every unit is uniquely identifiable (`F-02`, `R-08`).
- **Acceptance Criteria:**
  - **Given** a serial formatted as `PRODUCT-YYYYMMDD-NNNNNN-C` where `C` equals the sum of all digits in the product code, date, and sequence modulo 10, **when** the serial is registered against a production order, **then** it is saved with status `produced`.
  - **Given** a serial number whose final check digit `C` does not match the modulo-10 calculation, **when** registration is attempted, **then** the system rejects it (`422`, test `T-07`).

---

### US-F03: Component Lot Consumption Recording
- **Story:** As a shop-floor operator, I want to record component lot consumption against a production order and operation sequence so that material usage is 100% traceable (`F-03`, `R-02`).
- **Acceptance Criteria:**
  - **Given** an `available` or `released` lot with sufficient quantity, **when** a production order consumes `qty_used`, **then** the lot quantity decreases by `qty_used` (becoming `consumed` if quantity hits `0`) and an append-only `consume` genealogy link is recorded.
  - **Given** a lot currently on `hold`, **when** consumption is attempted, **then** the operation is blocked (`409`, test `T-03`).
  - **Given** `qty_used` greater than the lot's available quantity, **when** consumption is attempted, **then** the system rejects it (`422`) so quantity never goes below zero.

---

### US-F04: Lot Splits and Merges with Genealogy Preservation
- **Story:** As a materials handler, I want to split a lot into child lots or merge compatible lots while preserving parent-child links so that genealogy remains unbroken (`F-04`, `R-01`, `R-04`).
- **Acceptance Criteria:**
  - **Given** a parent lot of quantity `100` (not on hold), **when** it is split into child lots of `60` and `40`, **then** two new child lots are created and `split` links are appended (`T-01`).
  - **Given** split quantities that are negative or do not sum to the parent quantity (such as `60` and `50` from `100`), **when** a split is attempted, **then** the system rejects it (`422`, `R-01`, `T-02`).
  - **Given** two or more lots with the same `item_id` and `supplier_id`, **when** they are merged, **then** a new combined lot is created and `merge` links are appended without editing historical rows (`R-04`).

---

### US-F05: Customer Shipment Linking
- **Story:** As a shipping clerk, I want to record customer shipments linked to specific serial numbers or lot quantities so that customer deliveries are traceable (`F-05`, `R-02`).
- **Acceptance Criteria:**
  - **Given** valid finished serials or `available` lot quantities, **when** a shipment is created with `ship_id`, `customer_id`, and `ship_date`, **then** `shipment` and `shipment_line` records are saved and `ship` genealogy links are appended.
  - **Given** a shipment line referencing a lot on `hold`, **when** shipment creation is attempted, **then** the system rejects it (`409`).

---

### US-F06: Recursive Backward and Forward Trace Queries
- **Story:** As a quality engineer, I want to run backward and forward trace queries from any serial or lot so that I can identify root-cause raw materials and downstream products within minutes (`F-06`, `R-05`, `R-07`).
- **Acceptance Criteria:**
  - **Given** a finished serial `S1` produced from component lots `A` and `B` in `PO1`, **when** a backward trace runs, **then** it recursively returns lots `A`, `B`, and `PO1` up to raw materials (`T-04`).
  - **Given** a component lot `A` used in `PO1` (`S1` shipped to `C1`, `S2` shipped to `C2`), **when** a forward trace runs, **then** it returns `PO1`, `S1`, `S2`, `C1`, and `C2` with zero pruning (`R-05`, `T-05`).
  - **Given** 12 months of data (~1 million genealogy links), **when** a trace query executes, **then** it completes in under 5 minutes (`R-07`, `T-08`).

---

### US-F07: Targeted Recall Scope Report
- **Story:** As a regulatory compliance officer, I want to generate a recall scope report for a defective lot number so that only affected shipments and customers are recalled (`F-07`, `R-06`).
- **Acceptance Criteria:**
  - **Given** a defective lot number, **when** the recall scope report runs, **then** it lists only the affected serials, shipments, and customers reached by that lot's forward trace (`R-06`) and calculates the exact unshipped `in_stock_qty` (`T-06`).
  - **Given** unrelated serials or shipments (such as `S9` or customer `C3` not using the affected lot), **when** the report runs, **then** they are excluded from the recall list (`T-06`).

---

### US-F08: Lot Hold and Quality-Approved Release
- **Story:** As a quality inspector, I want to place suspect lots on hold and require a quality approval reference to release them so that non-conforming material never reaches production or customers (`F-08`, `R-02`).
- **Acceptance Criteria:**
  - **Given** an unconsumed lot, **when** a hold request with a `reason` is submitted, **then** its status changes to `hold` and it cannot be consumed or shipped (`R-02`).
  - **Given** a lot on `hold`, **when** a release request is submitted with a valid `quality_approval_ref`, **then** its status changes to `released` while all existing genealogy traces remain intact.
  - **Given** a release request missing `quality_approval_ref`, **when** submitted, **then** the system rejects it (`422`).

---

## W1D2 Status Summary
- **Completed:** User stories and acceptance criteria for `F-01` through `F-08` mapped to `R-01` through `R-08` and test cases `T-01` through `T-08`.
- **Pending:** Adding `US-F01` through `US-F08` to the shared pod GitHub Projects board; beginning `W1D3` implementation (`config.py`).
- **Blockers:** None.