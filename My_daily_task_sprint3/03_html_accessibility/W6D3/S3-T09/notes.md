# TraceFlow – Split Lot Functionality

The Split Lot functionality allows users to divide an existing parent lot into two or more child lots while maintaining production traceability and lot genealogy.

Each child lot inherits the parent lot's item ID, supplier ID, and unit. The total quantity of all child lots must equal the original parent lot quantity.

The functionality is integrated with the Flask backend API and MySQL/SQLAlchemy database.

## Frontend 

Created the following files:

```text
frontend/
│
├── css/
│   └── split_lot.css
│
├── js/
│   └── split_lot.js
│
└── split_lot.html
```

## Backend API Integration

![Split Lot Page](screenshots/image.png)

### Split Lot Endpoint

**Method:** POST

**Endpoint:**

```text
/api/lots/<lot_id>/split
```

**Request Body:**

```json
{
  "child_lots": [
    {
      "lot_number": "LOT-CHILD-001",
      "item_id": "ITEM001",
      "quantity": 60,
      "unit": "kg",
      "supplier_id": "SUP001"
    },
    {
      "lot_number": "LOT-CHILD-002",
      "item_id": "ITEM001",
      "quantity": 40,
      "unit": "kg",
      "supplier_id": "SUP001"
    }
  ],
  "reason": "Divided parent lot into two child lots"
}
```

![Created Child Lots](screenshots/image-1.png)

**Successful Response:** `201 Created`

```json
{
  "message": "Lot split successfully",
  "child_lots": []
}
```

The backend uses the `split_lot()` service function to validate and create child lots.

## Backend Validations

The following validations are implemented:

- At least two child lots are required.
- Parent lots with `hold` status cannot be split.
- Parent lots with `consumed` status cannot be split.
- Child quantities must be positive.
- Child quantities must have a maximum of three decimal places.
- Total child quantity must equal parent lot quantity.
- Child lot number is required.
- Child lot must have the same item ID as the parent.
- Child lot must have the same supplier as the parent.
- Child lot must use the same unit as the parent.

## Lot Genealogy Management

After successful splitting:

1. New child lot records are created.
2. Genealogy links are created between the parent and each child lot.
3. The relationship type is stored as `split`.
4. The split reason is recorded.
5. The parent lot status is updated to `consumed`.
6. Database changes are committed together.

If an error occurs, the database transaction is rolled back.

This maintains backward and forward traceability between parent and child lots.

## Testing Scenarios

The following scenarios were tested:

![Split Lot Status Validation](screenshots/image-2.png)

| Test Scenario | Expected Result |
|---|---|
| Split an available lot | Splitting allowed |
| Split a held lot | Splitting rejected |
| Split a consumed lot | Splitting rejected |
| Create fewer than two child lots | Validation error |
| Enter zero or negative quantity | Validation error |
| Child total less than parent quantity | Validation error |
| Child total greater than parent quantity | Validation error |
| Child total equal to parent quantity | Splitting allowed |
| Enter a different item ID | Validation error |
| Enter a different supplier ID | Validation error |
| Enter a different unit | Validation error |
