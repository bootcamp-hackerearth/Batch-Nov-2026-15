ALLOWED_STATUSES = {"available", "hold", "released", "consumed"}


def validate_item_payload(data, partial=False):
    """Validate incoming JSON for POST/PUT (partial=False) or PATCH (partial=True)."""
    if not isinstance(data, dict):
        return ["Request body must be a valid JSON object."]

    errors = []

    # Name validation
    if not partial or "name" in data:
        name = data.get("name")
        if not isinstance(name, str) or not name.strip():
            errors.append("Field 'name' must be a non-empty string.")

    # Quantity validation
    if not partial or "quantity" in data:
        quantity = data.get("quantity")
        if isinstance(quantity, bool) or not isinstance(quantity, (int, float)) or quantity < 0:
            errors.append("Field 'quantity' must be a number >= 0.")

    # Status validation (optional on create, defaults to 'available')
    if "status" in data:
        status = data.get("status")
        if status not in ALLOWED_STATUSES:
            errors.append(f"Field 'status' must be one of: {sorted(ALLOWED_STATUSES)}.")

    return errors