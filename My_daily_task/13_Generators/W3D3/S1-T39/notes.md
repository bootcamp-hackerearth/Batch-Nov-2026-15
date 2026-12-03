#### F-08: Hold and Release
- Implemented Hold and Release functionality for lots.
- Lots with status **"hold"** cannot be consumed in production.
- Lots with status **"hold"** cannot be shipped.
- Only lots with status **"available"** can be used.

#### R-01: Split Quantity Validation
- Validated that split quantities equal the parent lot quantity.
- Prevented negative or zero quantities during split operations.
- Ensured inventory consistency after splitting lots.

#### R-02: Hold Restriction
- Added validation to block lot consumption when status is **hold**.
- Added validation to block shipment creation for held lots.
- Ensured held inventory remains unavailable until released.

#### R-03: Unique Lot Number Validation
- Enforced uniqueness of lot numbers per item and supplier.
- Prevented duplicate lot creation.
- Maintained accurate traceability records.
