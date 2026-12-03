![alt text](screenshots/image.png)

### Forward Trace (F-06)
- Implemented forward trace using a queue.
- Finds all child lots and associated serial numbers.
- Collects related production order IDs.
- Useful for tracking where raw materials are used.

### Recall (F-07)
- Implemented recall functionality using forward trace results.
- Identifies affected serial numbers and shipments.
- Calculates available stock quantity.
- Useful for identifying products affected by a lot issue.

### Serial Check Digit (F-02, R-08)
- Implemented serial number generation using product part, date part, and sequence.
- Calculates the check digit using modulo 10.
- Added serial number validation to verify the check digit.