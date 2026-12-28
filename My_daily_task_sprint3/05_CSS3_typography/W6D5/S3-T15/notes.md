# TraceFlow – Production Traceability & Lot Genealogy

### Release Lot from Hold
- Added a Release modal to `view_lots.html`.
- The modal displays the selected hold ID.
- Added fields for:
  - Quality Approval Reference
  - Release Reason
- Connected the Release form to the Flask release endpoint.
- Sends a `POST` request with JSON containing `quality_approval_reference` and `release_reason`.
- Disables the Release button while the request is processing and displays a processing indicator.
- On success, closes the modal, displays a success message, and reloads the lots table.
- On failure, displays the returned error message and re-enables the button.
- Added modal closing through the close icon, Cancel button, clicking outside the modal, and the Escape key.

---

## 2. API endpoints used

Base URL used by the frontend:

```text
http://127.0.0.1:5000
```

| Purpose | Method | Endpoint |
|---|---|---|
| Fetch all lots | GET | `/api/lots` |
| Place a lot on hold | POST | `/api/holds/lots/{lot_id}` |
| Get hold history for a lot | GET | `/api/holds/lots/{lot_id}` |
| Release a hold | POST | `/api/holds/{hold_id}/release` |

![alt text](screenshots/image.png)

### Place-hold request body

```json
{
  "hold_reason": "Quality inspection required",
  "inspection_reference": "QC-INS-001"
}
```

### Release-hold request body

```json
{
  "quality_approval_reference": "QC-APP-001",
  "release_reason": "Quality inspection completed and approved"
}
```
![alt text](screenshots/image-1.png)

---

