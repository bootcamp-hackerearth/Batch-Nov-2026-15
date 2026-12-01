# User Stories and Acceptance Criteria

![alt text](screenshots/capstone_userstories.png)

## F-01: Lot and Serial Capture at Material Issue

**User Story**
As a production operator, I want to capture lot and serial numbers during material issue so that material consumption can be traced accurately.

**Acceptance Criteria**
- User can enter or scan lot numbers during material issue.
- User can enter or scan serial numbers where applicable.
- System validates lot and serial number existence.
- Material issue cannot be completed without required traceability data.
- Transaction is stored with timestamp and user details.

---

## F-02: Lot and Serial Capture at Finished Goods Receipt

**User Story**
As a production operator, I want to capture lot and serial information for finished goods so that manufactured products are fully traceable.

**Acceptance Criteria**
- User can assign lot numbers to finished goods.
- User can generate or enter serial numbers.
- System validates serial number uniqueness.
- Finished goods receipt is saved with traceability information.
- Audit history is maintained.

---

## F-03: Genealogy Graph Query - Backward Trace

**User Story**
As a quality engineer, I want to trace a finished product back to its raw material lots so that I can investigate quality issues.

**Acceptance Criteria**
- User can search by lot number or serial number.
- System displays all consumed raw material lots.
- Parent-child relationships are visible.
- Results are displayed within acceptable response time.
- Query results can be exported.

---

## F-04: Genealogy Graph Query - Forward Trace

**User Story**
As a quality engineer, I want to trace raw material lots forward to finished goods so that I can identify impacted products.

**Acceptance Criteria**
- User can search using a raw material lot.
- System displays all related WIP and finished goods lots.
- Serial numbers are displayed when available.
- Relationships are presented in graph and list formats.
- Results can be exported.

---

## F-05: Lot Status Management

**User Story**
As a quality manager, I want to manage lot status so that non-conforming materials can be controlled.

**Acceptance Criteria**
- User can change lot status to Hold.
- User can release a held lot.
- Status changes require authorization.
- System records reason and audit history.
- Held lots cannot be issued to production.

---

## F-06: Backward Trace Report

**User Story**
As a compliance officer, I want a backward trace report so that I can identify all materials used in a finished product.

**Acceptance Criteria**
- User selects a finished lot or serial number.
- System generates complete genealogy information.
- Consumed material lots are listed.
- Report can be downloaded as PDF or Excel.
- Report includes generation date and user details.

---

## F-07: Forward Trace and Recall Report

**User Story**
As a quality manager, I want a recall scope report so that I can identify all affected products and shipments.

**Acceptance Criteria**
- User enters impacted raw material lot.
- System identifies all affected finished goods.
- System identifies affected customer shipments.
- Report can be exported.
- Recall report includes quantity and shipment details.

---

## F-08: Serial Check Digit Validation

**User Story**
As a warehouse operator, I want serial numbers to be validated using check digits so that data entry errors are reduced.

**Acceptance Criteria**
- System automatically validates serial check digits.
- Invalid serial numbers are rejected.
- Error message identifies validation failure.
- Validation is applied during receiving, production, and shipping transactions.
- Validation rules are configurable.

---