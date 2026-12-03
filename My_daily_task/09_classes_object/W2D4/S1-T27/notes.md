### F-01: Lot Master
- Created the Lot model using SQLAlchemy.
- Added fields for lot ID, item ID, lot number, quantity, unit, received date, supplier details, and status.
- Set default lot status as `available`.
- Defined lot information for raw material tracking.

### F-02: Serial Numbers
- Created the Serial model using SQLAlchemy.
- Added fields for serial number, item ID, production order ID, produced date, and status.
- Implemented serial number generation using product code, date, and sequence.
- Calculated the check digit using modulo 10.
- Implemented serial number validation to verify the check digit.
- Added assert-based tests to check serial generation and validation.