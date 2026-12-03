
# User Stories and Acceptance Criteria
## MFG-CP-03 – Manufacturing Shop Floor Execution

This document contains the user stories and acceptance criteria for the main features of the Manufacturing Shop Floor Execution project.

---

## F-01: Lot Master

**User Story:**  
As an inventory operator, I want to create and manage material lots so that I can track them.

**Acceptance Criteria:**
- Create a lot with a unique lot ID.
- Store item, supplier, and quantity details.
- Prevent duplicate lot numbers.
- View and update lot details.

## F-02: Serial Numbers

**User Story:**  
As a production operator, I want to generate serial numbers for finished products so that each product can be identified.

**Acceptance Criteria:**
- Generate a unique serial number.
- Follow the required serial number format.
- Prevent duplicate serial numbers.
- Link serial numbers to production orders.

## F-03: Consumption

**User Story:**  
As a production operator, I want to record consumed materials so that I can track material usage.

**Acceptance Criteria:**
- Record lot ID and consumed quantity.
- Update available lot quantity.
- Prevent consumption beyond available quantity.
- Do not allow consumption of lots on hold.

## F-04: Lot Splits and Merges

**User Story:**  
As an inventory operator, I want to split and merge lots while maintaining their history.

**Acceptance Criteria:**
- Split one lot into multiple lots.
- Merge multiple lots into one lot.
- Maintain parent and child lot relationships.
- Keep the complete lot history.

## F-05: Shipment

**User Story:**  
As a shipping operator, I want to record product shipments so that delivered products can be tracked.

**Acceptance Criteria:**
- Create shipment records.
- Store customer and shipment details.
- Link shipped products to their serial numbers or lots.
- Prevent shipment of lots on hold.

## F-06: Traceability

**User Story:**  
As a quality manager, I want to trace products backward and forward so that I can identify affected products and customers.

**Acceptance Criteria:**
- Trace products back to component lots.
- Trace component lots to finished products.
- Identify related shipments and customers.
- Complete traceability within five minutes.

## F-07: Recall Report

**User Story:**  
As a quality manager, I want to generate recall reports so that I can identify affected products and customers.

**Acceptance Criteria:**
- Generate reports using a defective lot ID.
- List affected products and shipments.
- Display affected customers.
- Exclude unrelated products.

## F-08: Hold and Release

**User Story:**  
As a quality manager, I want to put defective lots on hold and release them after approval.

**Acceptance Criteria:**
- Change lot status to Hold.
- Prevent held lots from being consumed or shipped.
- Allow release after quality approval.
- Maintain lot history after release.

---
