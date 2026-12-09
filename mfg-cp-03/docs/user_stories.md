# User stories with acceptance criteria (S1-T06)

Personas: **Quality team** (trace-back), **Customer service** (shipment visibility), **Regulatory affairs** (recall evidence).

| ID | Story | Acceptance criteria |
|---|---|---|
| F-01 | As a **materials handler**, I want to record each received lot with its supplier lot, so that every component can be traced to its source. | Given a receipt, a lot is stored with item, lot number, quantity, unit, supplier, supplier lot and received time, status `available`. A second lot with the same number for the same item and supplier is rejected (422). |
| F-02 | As a **production operator**, I want finished goods to get a valid serial number, so that each unit is uniquely identifiable. | Serial matches `PRODUCT-YYYYMMDD-NNNNNN-C`; C equals the digit sum of the first part mod 10; wrong check digit, bad format or duplicate is rejected (422); an accepted serial is linked to its production order. |
| F-03 | As a **production operator**, I want to record which lot an order consumes at each operation, so that the order's material history is complete. | Each consumption stores order, operation sequence, lot, quantity and time; lot quantity falls by that amount and never below zero (422 if above available); a held lot is refused (409). |
| F-04 | As a **quality engineer**, I want to split and merge lots without losing history, so that parent-child links stay intact. | Split parts sum exactly to the parent quantity (else 422) and create child lots with `split` links; merge accepts only same item and supplier, creates one new lot with `merge` links; failed requests change nothing. |
| F-05 | As **customer service**, I want shipments linked to serials or lot quantities, so that I can see what each customer received. | A shipment stores customer, date and lines; each serial line links to its order and consumed lots; held lots are refused (409); a serial cannot ship twice; an invalid line rejects the whole shipment. |
| F-06 | As a **quality engineer**, I want backward and forward trace queries, so that I can find the cause and the impact of a defect. | Backward from a serial or finished lot returns all component lots and orders up to raw material; forward from a lot returns all orders, serials, shipments and customers, including through splits and merges, with no pruning; unknown subject gives 404. |
| F-07 | As **regulatory affairs**, I want a recall scope for a lot number, so that recall is limited to what is affected. | Report lists affected serials, shipments, customers and quantity still in stock; it excludes serials and customers reached only through other lots; unknown number gives 404. |
| F-08 | As a **quality manager**, I want to hold and release lots, so that suspect material is never used. | A held lot cannot be consumed, shipped, split or merged (409); release requires a quality approval reference (422 if missing); a consumed lot cannot be held (409); existing traces do not change. |

Adding these to the GitHub Projects board is a manual team step and is not included here.
