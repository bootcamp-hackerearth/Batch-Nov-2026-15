
from datetime import datetime, timezone
from decimal import Decimal

from lots.lots import Lot, LotStatus, GenealogyLink


def split_lot(parent_lot, child_quantities, child_lot_numbers):
    """
    Split one parent lot into multiple child lots.

    The total quantity of all child lots must equal
    the original parent lot quantity.

    Returns:
        A tuple containing child lots and genealogy links.
    """

    if parent_lot.status == LotStatus.HOLD:
        raise ValueError("Cannot split a lot on hold")

    if parent_lot.status == LotStatus.CONSUMED:
        raise ValueError("Cannot split a consumed lot")

    if not child_quantities:
        raise ValueError("At least one child quantity is required")

    if len(child_quantities) != len(child_lot_numbers):
        raise ValueError(
            "Each child quantity must have a lot number"
        )

    if len(set(child_lot_numbers)) != len(child_lot_numbers):
        raise ValueError("Child lot numbers must be unique")

    quantities = [
        Decimal(str(quantity))
        for quantity in child_quantities
    ]

    if any(quantity <= 0 for quantity in quantities):
        raise ValueError("Child quantities must be positive")

    total_quantity = sum(quantities, Decimal("0"))

    if total_quantity != parent_lot.quantity:
        raise ValueError(
            "Child quantities must equal parent quantity"
        )

    children = []
    genealogy_links = []

    for quantity, lot_number in zip(
        quantities, child_lot_numbers
    ):
        if not lot_number:
            raise ValueError("Child lot number cannot be empty")

        child = Lot(
            item_id=parent_lot.item_id,
            lot_number=lot_number,
            quantity=quantity,
            unit=parent_lot.unit,
            received_at=datetime.now(timezone.utc),
            supplier_id=parent_lot.supplier_id,
            supplier_lot_no=parent_lot.supplier_lot_no
        )

        link = GenealogyLink(
            parent_lot_id=parent_lot.lot_id,
            child_lot_id=child.lot_id,
            operation="SPLIT",
            quantity=quantity
        )

        children.append(child)
        genealogy_links.append(link)

    # Parent lot is no longer available as inventory.
    parent_lot.quantity = Decimal("0")
    parent_lot.status = LotStatus.CONSUMED

    return children, genealogy_links


def merge_lots(parent_lots, new_lot_number):
    """
    Merge multiple lots into one new lot.

    All parent lots must belong to the same item and supplier.

    Returns:
        The new merged lot and genealogy links.
    """

    if len(parent_lots) < 2:
        raise ValueError("At least two lots are required")

    if not new_lot_number:
        raise ValueError("New lot number cannot be empty")

    if len({lot.lot_id for lot in parent_lots}) != len(parent_lots):
        raise ValueError("Duplicate parent lots are not allowed")

    first_lot = parent_lots[0]

    total_quantity = Decimal("0")

    for lot in parent_lots:

        if lot.status in (
            LotStatus.HOLD,
            LotStatus.CONSUMED
        ):
            raise ValueError(
                f"Lot {lot.lot_number} cannot be merged"
            )

        if lot.item_id != first_lot.item_id:
            raise ValueError(
                "All lots must have the same item ID"
            )

        if lot.supplier_id != first_lot.supplier_id:
            raise ValueError(
                "All lots must have the same supplier"
            )

        if lot.unit != first_lot.unit:
            raise ValueError(
                "All lots must have the same unit"
            )

        if lot.quantity <= 0:
            raise ValueError("Lot quantity must be positive")

        total_quantity += lot.quantity

    # Create the new merged lot.
    merged_lot = Lot(
        item_id=first_lot.item_id,
        lot_number=new_lot_number,
        quantity=total_quantity,
        unit=first_lot.unit,
        received_at=datetime.now(timezone.utc),
        supplier_id=first_lot.supplier_id
    )

    genealogy_links = []

    for lot in parent_lots:

        link = GenealogyLink(
            parent_lot_id=lot.lot_id,
            child_lot_id=merged_lot.lot_id,
            operation="MERGE",
            quantity=lot.quantity
        )

        genealogy_links.append(link)

    # Original lots are no longer available as inventory.
    for lot in parent_lots:
        lot.quantity = Decimal("0")
        lot.status = LotStatus.CONSUMED

    return merged_lot, genealogy_links
