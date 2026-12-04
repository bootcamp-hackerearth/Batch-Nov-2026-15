"""Input cleaning and validation helpers (feature/input-cleaning)."""
from __future__ import annotations

from decimal import Decimal, InvalidOperation
from typing import Any, Optional

from .errors import ValidationError

QTY_QUANT = Decimal("0.001")          # NUMERIC(12,3)
MAX_QTY = Decimal("999999999.999")


def clean_text(value: Any, field: str, *, required: bool = True) -> Optional[str]:
    if value is None:
        if required:
            raise ValidationError(f"{field} is required")
        return None
    if not isinstance(value, str):
        raise ValidationError(f"{field} must be text")
    value = value.strip()
    if not value:
        if required:
            raise ValidationError(f"{field} is required")
        return None
    return value


def to_quantity(value: Any, field: str = "quantity", *, allow_zero: bool = False) -> Decimal:
    if isinstance(value, bool) or value is None:
        raise ValidationError(f"{field} must be a number")
    try:
        qty = value if isinstance(value, Decimal) else Decimal(str(value).strip())
    except (InvalidOperation, ValueError):
        raise ValidationError(f"{field} must be a number") from None
    if not qty.is_finite():
        raise ValidationError(f"{field} must be a finite number")
    if qty < 0:
        raise ValidationError(f"{field} must not be negative")
    if qty == 0 and not allow_zero:
        raise ValidationError(f"{field} must be greater than zero")
    if qty.as_tuple().exponent < -3 and qty != qty.quantize(QTY_QUANT):
        raise ValidationError(f"{field} allows at most 3 decimal places")
    if qty > MAX_QTY:
        raise ValidationError(f"{field} exceeds the maximum of {MAX_QTY}")
    return qty.quantize(QTY_QUANT)


def to_operation_seq(value: Any) -> int:
    if isinstance(value, bool):
        raise ValidationError("operation_seq must be a whole number")
    if isinstance(value, str) and value.strip().isdigit():
        value = int(value.strip())
    if not isinstance(value, int):
        raise ValidationError("operation_seq must be a whole number")
    if value < 1:
        raise ValidationError("operation_seq must be 1 or greater")
    return value
