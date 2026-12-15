# Recall Scope API & Hold API

### 1. Implemented Recall Scope API

**Endpoint**

```http
GET /api/v1/recall-scope?lot_number=<lot_number>
```

### Work Done
- Implemented API to retrieve the recall scope for a given lot number.
- Returned the affected lots/records related to the selected lot.
- Added validation for invalid or non-existing lot numbers.
- Returned **404 Not Found** when the lot number does not exist.
- Tested successful and error responses using Postman.

![alt text](image-1.png)

---

### 2. Implemented Lot Hold API

**Endpoint**

```http
POST /api/v1/lots/{lot_id}/hold
```

### Work Done
- Implemented API to place a lot on hold.
- Added business rule validations before updating the lot status.
- Returned a successful response when the hold was applied.
- Implemented **409 Conflict** response when the lot was already consumed and cannot be placed on hold.
- Tested all scenarios using Postman.

![alt text](image.png)
