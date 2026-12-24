import uuid


def new_uuid() -> str:
    return str(uuid.uuid4())


def is_valid_uuid(value: object) -> bool:
    if not isinstance(value, str):
        return False
    text = value.strip()
    if len(text) != 36:
        return False
    try:
        parsed = uuid.UUID(text)
    except ValueError:
        return False
    return str(parsed) == text.lower()


def normalize_uuid(value: str, field_name: str = "id") -> str:
    if not is_valid_uuid(value):
        raise ValueError(f"Invalid UUID for {field_name}: {value!r}")
    return value.strip().lower()


def is_non_empty_text(value: object, max_len: int = 64) -> bool:
    if not isinstance(value, str):
        return False
    cleaned = value.strip()
    return 1 <= len(cleaned) <= max_len